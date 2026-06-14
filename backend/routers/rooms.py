from fastapi import APIRouter, HTTPException
import json

from ..database import get_connection, row_to_dict
from ..models import RoomConfig

router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("")
def list_rooms():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM rooms ORDER BY updated_at DESC").fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@router.get("/{room_id}")
def get_room(room_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Room not found")
    return row_to_dict(row)


@router.post("")
def create_room(config: RoomConfig):
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO rooms (name, length, width, height,
           source_x, source_y, source_z,
           receiver_x, receiver_y, receiver_z,
           materials_json, ism_order, room_usage)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            config.name, config.length, config.width, config.height,
            config.source.x, config.source.y, config.source.z,
            config.receiver.x, config.receiver.y, config.receiver.z,
            json.dumps(config.materials.model_dump()),
            config.ism_order, config.room_usage,
        ),
    )
    conn.commit()
    room_id = cursor.lastrowid
    conn.close()
    return {"id": room_id}


@router.put("/{room_id}")
def update_room(room_id: int, config: RoomConfig):
    conn = get_connection()
    row = conn.execute("SELECT id FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Room not found")
    conn.execute(
        """UPDATE rooms SET name=?, length=?, width=?, height=?,
           source_x=?, source_y=?, source_z=?,
           receiver_x=?, receiver_y=?, receiver_z=?,
           materials_json=?, ism_order=?, room_usage=?, updated_at=CURRENT_TIMESTAMP
           WHERE id=?""",
        (
            config.name, config.length, config.width, config.height,
            config.source.x, config.source.y, config.source.z,
            config.receiver.x, config.receiver.y, config.receiver.z,
            json.dumps(config.materials.model_dump()),
            config.ism_order, config.room_usage, room_id,
        ),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@router.delete("/{room_id}")
def delete_room(room_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM rooms WHERE id = ?", (room_id,))
    conn.commit()
    conn.close()
    return {"ok": True}
