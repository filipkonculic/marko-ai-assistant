from rest_framework import serializers


class FunctionalityContextSerializer(serializers.Serializer):
    functionality_code = serializers.SlugField(max_length=100)


class ProfileListQuerySerializer(FunctionalityContextSerializer):
    pass


class RevisionListQuerySerializer(serializers.Serializer):
    profile_id = serializers.IntegerField(min_value=1)
