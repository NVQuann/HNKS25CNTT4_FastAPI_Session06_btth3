from fastapi import FastAPI, HTTPException
from typing import Optional
from pydantic import BaseModel, Field

app = FastAPI()

class CreateRoom(BaseModel):
    code: str = Field(min_length=1, description="Mã phòng không được để trống")
    name: str = Field(min_length=1, description="Tên phòng không được để trống")
    capacity: int = Field(gt=0, description="Sức chứa phải lớn hơn 0")
    status: str = Field(description="Trạng thái phòng")

class CreateBooking(BaseModel):
    room_id: int = Field(description="ID của phòng học")
    class_name: str = Field(min_length=1, description="Tên lớp học không được để trống")
    student_count: int = Field(gt=0, description="Số lượng học viên phải lớn hơn 0")
    date: str = Field(description="Ngày đặt lịch (VD: YYYY-MM-DD)")
    slot: str = Field(description="Ca học")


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


@app.post("/rooms", status_code=201)
def create_room(room: CreateRoom):
    allowed_status = ["AVAILABLE", "IN_USE", "MAINTENANCE"]
    if room.status.upper() not in allowed_status:
        raise HTTPException(status_code=400, detail="Trạng thái phòng không hợp lệ")

    for r in rooms:
        if r['code'].upper() == room.code.upper():
            raise HTTPException(status_code=400, detail="Mã phòng học đã tồn tại")
            
    new_id = max((r['id'] for r in rooms), default=0) + 1
    new_room = {'id': new_id, **room.dict()}
    rooms.append(new_room)
    return {
        "status": 201,
        "message": "Thêm phòng học thành công",
        "data": new_room
    }

@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = None, 
    status: Optional[str] = None, 
    min_capacity: Optional[int] = None
):
    filtered_rooms = []
    for r in rooms:
        if keyword:
            kw = keyword.strip().lower()
            if kw not in r['code'].lower() and kw not in r['name'].lower():
                continue
                
        if status and r['status'].upper() != status.strip().upper():
            continue
            
        if min_capacity is not None and r['capacity'] < min_capacity:
            continue
            
        filtered_rooms.append(r)
    return filtered_rooms

@app.get("/rooms/{room_id}")
def get_room_id(room_id: int):
    for r in rooms:
        if r['id'] == room_id:
            return {
                "status": 200,
                "data": r
            }
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}")
def update_room_id(room_id: int, update_room: CreateRoom):
    allowed_status = ["AVAILABLE", "IN_USE", "MAINTENANCE"]
    if update_room.status.upper() not in allowed_status:
        raise HTTPException(status_code=400, detail="Trạng thái phòng không hợp lệ")

    target_room = None
    for r in rooms:
        if r['id'] == room_id:
            target_room = r
            break
            
    if not target_room:
        raise HTTPException(status_code=404, detail="Room not found")
        
    for r in rooms:
        if r['id'] != room_id and r['code'].upper() == update_room.code.upper():
            raise HTTPException(status_code=400, detail="Mã phòng học đã tồn tại")
            
    target_room.update(update_room.dict())
    return {
        "status": 200,
        "message": "Cập nhật thông tin phòng thành công",
        "data": target_room
    }

@app.delete("/rooms/{room_id}")
def delete_room_id(room_id: int):
    for index, r in enumerate(rooms):
        if r['id'] == room_id:
            deleted_room = rooms.pop(index)
            return {
                "status": 200,
                "message": "Xóa phòng học thành công",
                "data": deleted_room
            }
    raise HTTPException(status_code=404, detail="Room not found")


@app.post("/room-bookings", status_code=201)
def create_room_booking(booking: CreateBooking):
    allowed_slots = ["MORNING", "AFTERNOON", "EVENING"]
    if booking.slot.upper() not in allowed_slots:
        raise HTTPException(status_code=400, detail="Ca học không hợp lệ")

    target_room = None
    for r in rooms:
        if r['id'] == booking.room_id:
            target_room = r
            break
            
    if not target_room:
        raise HTTPException(status_code=400, detail="Phòng học không tồn tại")
        
    if target_room['status'] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Phòng đang bảo trì hoặc đang được sử dụng, không thể đặt lịch")
        
    if booking.student_count > target_room['capacity']:
        raise HTTPException(
            status_code=400, 
            detail=f"Số lượng học viên vượt quá sức chứa phòng ({target_room['capacity']})"
        )
        
    for b in room_bookings:
        if b['room_id'] == booking.room_id and b['date'] == booking.date and b['slot'].upper() == booking.slot.upper():
            raise HTTPException(status_code=400, detail="Phòng đã bị trùng lịch sử dụng vào ngày và ca học này")
            
    new_id = max((b['id'] for b in room_bookings), default=0) + 1
    new_booking = {'id': new_id, **booking.dict()}
    room_bookings.append(new_booking)
    
    return {
        "status": 201,
        "message": "Đặt lịch sử dụng phòng học thành công",
        "data": new_booking
    }

@app.get("/room-bookings")
def get_room_bookings():
    return room_bookings