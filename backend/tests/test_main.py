from main import app


from uuid import uuid4

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Event Ticket Booking API is running"
    }


def test_update_and_delete_event():
    event_code = f"TEST-{uuid4().hex[:8]}"

    event_data = {
        "event_code": event_code,
        "name": "Original Event",
        "venue": "Bengaluru",
        "category": "concert",
        "date_time": "2027-08-15T18:00:00",
        "ticket_price": 1000,
        "seats_available": 50
    }

    create_response = client.post(
        "/api/events",
        json=event_data
    )

    assert create_response.status_code == 200

    event_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/events/{event_id}",
        json={"name": "Updated Music Festival"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Music Festival"

    delete_response = client.delete(
        f"/api/events/{event_id}"
    )

    assert delete_response.status_code == 204
