from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]


class Room(BaseModel):
    id: int
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(gt=0)
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]


class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(gt=0)
    date: str
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]


@app.get("/rooms")
def get_rooms(
    keyword: str | None = Query(default=None),
    status: str | None = Query(default=None),
    min_capacity: int | None = Query(default=None, ge=0)
):
    result = rooms

    if keyword:
        keyword = keyword.lower()
        result = [
            r for r in result
            if keyword in r["code"].lower()
            or keyword in r["name"].lower()
        ]

    if status:
        result = [r for r in result if r["status"] == status]

    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]

    return result


@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.post("/rooms")
def add_room(room: Room):
    for r in rooms:
        if r["id"] == room.id:
            raise HTTPException(
                status_code=400,
                detail="ID already exists"
            )

    for r in rooms:
        if r["code"].lower() == room.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Room code already exists"
            )

    rooms.append(room.model_dump())

    return {
        "success": "Thêm phòng thành công",
        "data": room
    }


@app.put("/rooms/{room_id}")
def update_room(room_id: int, updated_room: Room):
    for room in rooms:
        if room["id"] == room_id:

            for r in rooms:
                if (
                    r["id"] != room_id
                    and r["code"].lower() == updated_room.code.lower()
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Room code already exists"
                    )

            room["code"] = updated_room.code
            room["name"] = updated_room.name
            room["capacity"] = updated_room.capacity
            room["status"] = updated_room.status

            return {
                "success": "Cập nhật thành công",
                "data": room
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            rooms.remove(room)

            return {
                "success": "Xóa thành công",
                "data": room
            }

    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )


@app.get("/room-bookings")
def get_room_bookings():
    return room_bookings


@app.post("/room-bookings")
def add_room_booking(booking: RoomBooking):

    room = None

    for r in rooms:
        if r["id"] == booking.room_id:
            room = r
            break

    if room is None:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    if room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Room is not available"
        )

    if booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Student count exceeds room capacity"
        )

    for b in room_bookings:
        if (
            b["room_id"] == booking.room_id
            and b["date"] == booking.date
            and b["slot"] == booking.slot
        ):
            raise HTTPException(
                status_code=400,
                detail="Room is already booked for this date and slot"
            )

    new_booking = booking.model_dump()
    new_booking["id"] = len(room_bookings) + 1

    room_bookings.append(new_booking)

    return {
        "success": "Đặt phòng thành công",
        "data": new_booking
    }