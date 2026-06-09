from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

app = FastAPI()

db = {
    "tokens": {"valid_token_123": "user@test.com"},
    "events": {5: {"name": "Концерт", "price": 100}},
    "bookings": {}
}

@app.post("/api/auth/login")
def login(data: dict):
    if data.get("email") == "user@test.com" and data.get("password") == "Test1234!":
        return {"session_token": "valid_token_123"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/api/catalog/events/{event_id}")
def get_event(event_id: int):
    if event_id in db["events"]:
        return db["events"][event_id]
    raise HTTPException(status_code=404, detail="Event not found")

@app.post("/api/booking/create")
def create_booking(data: dict, authorization: str = Header(None)):
    token = authorization.replace("Bearer ", "")
    if token not in db["tokens"]:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    event_id = data.get("event_id")
    if event_id not in db["events"]:
        raise HTTPException(status_code=404, detail="Event not found")
    
    booking_id = 1
    db["bookings"][booking_id] = {"status": "pending", "event_id": event_id}
    return {"booking_id": booking_id, "status": "pending"}

@app.post("/api/payment/pay")
def pay(data: dict):
    booking_id = data.get("booking_id")
    if booking_id not in db["bookings"]:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if db["bookings"][booking_id]["status"] == "paid":
        raise HTTPException(status_code=409, detail="Booking already paid")
    
    if data.get("card_token") == "tok_test_valid":
        db["bookings"][booking_id]["status"] = "paid"
        return {"payment_status": "success"}
    else:
        db["bookings"][booking_id]["status"] = "failed"
        raise HTTPException(status_code=402, detail="Declined")
