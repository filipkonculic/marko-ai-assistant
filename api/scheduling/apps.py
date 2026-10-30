from django.apps import AppConfig


class SchedulingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "scheduling"

    def ready(self) -> None:
        from chat.functionality_registry import register_functionality
        from scheduling.message_results import serialize_calendar_proposal
        from scheduling.services import build_calendar_execution

        register_functionality(
            "calendar",
            execution_builder=build_calendar_execution,
            result_serializer=serialize_calendar_proposal,
        )
