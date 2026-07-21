import logging

from django.http import JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from .serializers import TripPlanRequestSerializer
from .trip_service import plan_trip

logger = logging.getLogger(__name__)


@api_view(["POST"])
def create_trip(request: Request) -> Response:
    serializer = TripPlanRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    try:
        result = plan_trip(
            current_location=data["current_location"],
            pickup_location=data["pickup_location"],
            dropoff_location=data["dropoff_location"],
            current_cycle_used_hrs=data["current_cycle_used_hrs"],
            departure_at=data.get("departure_at"),
        )
        return Response(result.to_dict(), status=status.HTTP_201_CREATED)
    except ValueError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as exc:
        logger.exception("Trip planning failed")
        return Response(
            {"detail": f"Upstream service error: {exc}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
def geocode_search(request: Request) -> Response:
    text = request.query_params.get("text", "").strip()
    if len(text) < 2:
        return Response([])
    try:
        from maps.geocoding import search_locations

        return Response(search_locations(text))
    except Exception as exc:
        logger.exception("Geocode search failed")
        return Response(
            {"detail": str(exc)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
def reverse_geocode(request: Request) -> Response:
    try:
        lat = float(request.query_params.get("lat", ""))
        lng = float(request.query_params.get("lng", ""))
    except (TypeError, ValueError):
        return Response({"detail": "lat and lng required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        from maps.geocoding import reverse_geocode

        return Response({"address": reverse_geocode(lat, lng)})
    except Exception as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)


@api_view(["GET"])
def health(_request: Request) -> Response:
    return Response({"status": "ok"})
