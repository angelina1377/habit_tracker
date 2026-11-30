from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.username", read_only=True)
    related_habit = serializers.PrimaryKeyRelatedField(
        queryset=Habit.objects.all(), allow_null=True, required=False
    )

    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("owner",)

    def validate_related_habit(self, value):
        if value is not None and not value.is_pleasant:
            raise serializers.ValidationError(
                "Связанной привычкой может быть только приятная привычка."
            )
        return value

    def validate_duration(self, value):
        if value > 120:
            raise serializers.ValidationError(
                "Время на выполнение не должно превышать 120 секунд."
            )
        return value

    def validate_periodicity(self, value):
        if not 1 <= value <= 7:
            raise serializers.ValidationError(
                "Периодичность должна быть от 1 до 7 дней."
            )
        return value

    def validate(self, data):
        instance = self.instance  # None при POST, привычка при PATCH
        is_pleasant = data.get("is_pleasant", getattr(instance, "is_pleasant", False))
        reward = data.get("reward", getattr(instance, "reward", None))
        related = data.get("related_habit", getattr(instance, "related_habit", None))

        if is_pleasant:
            if reward or related:
                raise serializers.ValidationError(
                    "Приятная привычка не может иметь вознаграждения или связанной привычки."
                )
        elif reward and related:
            raise serializers.ValidationError(
                "Нельзя одновременно указать вознаграждение и связанную привычку."
            )
        return data
