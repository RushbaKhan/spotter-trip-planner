from rest_framework import serializers


class TripPlanRequestSerializer(serializers.Serializer):
    current_location = serializers.CharField(max_length=255)
    pickup_location = serializers.CharField(max_length=255)
    dropoff_location = serializers.CharField(max_length=255)
    current_cycle_used_hrs = serializers.FloatField(min_value=0, max_value=70)
    departure_at = serializers.DateTimeField(required=False, allow_null=True)


class GeocodeSearchSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=255)
