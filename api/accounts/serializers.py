from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="name",
    )

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "groups",
        ]
        read_only_fields = fields


class AdminGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]
        read_only_fields = ["id"]


class AdminUserSerializer(serializers.ModelSerializer):
    groups = AdminGroupSerializer(many=True, read_only=True)
    group_ids = serializers.PrimaryKeyRelatedField(
        source="groups",
        queryset=Group.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "groups",
            "group_ids",
            "last_login",
            "date_joined",
        ]
        read_only_fields = ["id", "groups", "last_login", "date_joined"]
        extra_kwargs = {
            "email": {"allow_blank": False},
            "first_name": {"allow_blank": False},
            "last_name": {"allow_blank": False},
        }

    def validate(self, attrs):
        request = self.context.get("request")
        if request and self.instance == request.user:
            if attrs.get("is_active") is False:
                raise serializers.ValidationError(
                    {"is_active": ["Ne možete deaktivirati vlastiti nalog."]}
                )
            if attrs.get("is_staff") is False:
                raise serializers.ValidationError(
                    {"is_staff": ["Ne možete ukloniti vlastita administratorska prava."]}
                )
        is_staff = attrs.get(
            "is_staff",
            self.instance.is_staff if self.instance is not None else False,
        )
        if is_staff:
            attrs["groups"] = []
        return attrs


class AdminUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    group_ids = serializers.PrimaryKeyRelatedField(
        source="groups",
        queryset=Group.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )

    class Meta:
        model = get_user_model()
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "group_ids",
            "password",
        ]
        extra_kwargs = {
            "email": {"allow_blank": False, "required": True},
            "first_name": {"allow_blank": False, "required": True},
            "last_name": {"allow_blank": False, "required": True},
        }

    def validate(self, attrs):
        if attrs.get("is_staff", False):
            attrs["groups"] = []
        user = get_user_model()(
            username=attrs.get("username", ""),
            email=attrs.get("email", ""),
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )
        try:
            validate_password(attrs["password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": list(error.messages)}) from error
        return attrs


class AdminPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_password(self, value):
        try:
            validate_password(value, self.instance)
        except DjangoValidationError as error:
            raise serializers.ValidationError(list(error.messages)) from error
        return value

    def update(self, instance, validated_data):
        instance.set_password(validated_data["password"])
        instance.save(update_fields=["password"])
        return instance
