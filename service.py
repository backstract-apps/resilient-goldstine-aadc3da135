from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_shipments(
    request: Request,
    db: Session,
):

    query = db.query(models.Shipments)

    shipments_all = query.all()
    shipments_all = (
        [new_data.to_dict() for new_data in shipments_all]
        if shipments_all
        else shipments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shipments_all": shipments_all},
    }
    return res


async def get_shipments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Shipments)
    query = query.filter(and_(models.Shipments.id == id))

    shipments_one = query.first()

    shipments_one = (
        (
            shipments_one.to_dict()
            if hasattr(shipments_one, "to_dict")
            else vars(shipments_one)
        )
        if shipments_one
        else shipments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shipments_one": shipments_one},
    }
    return res


async def get_routes(
    request: Request,
    db: Session,
):

    query = db.query(models.Routes)

    routes_all = query.all()
    routes_all = (
        [new_data.to_dict() for new_data in routes_all] if routes_all else routes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routes_all": routes_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_routes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routes)
    query = query.filter(and_(models.Routes.id == id))

    routes_one = query.first()

    routes_one = (
        (routes_one.to_dict() if hasattr(routes_one, "to_dict") else vars(routes_one))
        if routes_one
        else routes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routes_one": routes_one},
    }
    return res


async def get_vehicles(
    request: Request,
    db: Session,
):

    query = db.query(models.Vehicles)

    vehicles_all = query.all()
    vehicles_all = (
        [new_data.to_dict() for new_data in vehicles_all]
        if vehicles_all
        else vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_all": vehicles_all},
    }
    return res


async def get_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    vehicles_one = query.first()

    vehicles_one = (
        (
            vehicles_one.to_dict()
            if hasattr(vehicles_one, "to_dict")
            else vars(vehicles_one)
        )
        if vehicles_one
        else vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_one": vehicles_one},
    }
    return res


async def post_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicles,
):
    license_plate: str = raw_data.license_plate
    vehicle_type: str = raw_data.vehicle_type
    capacity_kg: float = raw_data.capacity_kg
    vehicle_status: str = raw_data.vehicle_status
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "make": make,
        "year": year,
        "model": model,
        "capacity_kg": capacity_kg,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "license_plate": license_plate,
        "updated_at_dt": updated_at_dt,
        "vehicle_status": vehicle_status,
    }
    new_vehicles = models.Vehicles(**record_to_be_added)
    db.add(new_vehicles)
    db.commit()
    db.refresh(new_vehicles)
    vehicles_inserted_record = new_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_inserted_record": vehicles_inserted_record},
    }
    return res


async def post_routes(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutes,
):
    route_name: str = raw_data.route_name
    stops: str = raw_data.stops
    total_distance_km: float = raw_data.total_distance_km
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    assigned_date_dt: str = convert_to_datetime(raw_data.assigned_date_dt)
    route_status: str = raw_data.route_status
    driver_id: Union[int, float] = raw_data.driver_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "stops": stops,
        "driver_id": driver_id,
        "route_name": route_name,
        "route_status": route_status,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "assigned_date_dt": assigned_date_dt,
        "total_distance_km": total_distance_km,
        "estimated_duration_minutes": estimated_duration_minutes,
    }
    new_routes = models.Routes(**record_to_be_added)
    db.add(new_routes)
    db.commit()
    db.refresh(new_routes)
    routes_inserted_record = new_routes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routes_inserted_record": routes_inserted_record},
    }
    return res


async def put_routes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutesId,
):
    id: str = raw_data.id
    route_name: str = raw_data.route_name
    stops: str = raw_data.stops
    total_distance_km: float = raw_data.total_distance_km
    estimated_duration_minutes: Union[int, float] = raw_data.estimated_duration_minutes
    assigned_date_dt: str = convert_to_datetime(raw_data.assigned_date_dt)
    route_status: str = raw_data.route_status
    driver_id: Union[int, float] = raw_data.driver_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Routes)
    query = query.filter(and_(models.Routes.id == id))
    routes_edited_record = query.first()

    if routes_edited_record:
        for key, value in {
            "id": id,
            "stops": stops,
            "driver_id": driver_id,
            "route_name": route_name,
            "route_status": route_status,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "assigned_date_dt": assigned_date_dt,
            "total_distance_km": total_distance_km,
            "estimated_duration_minutes": estimated_duration_minutes,
        }.items():
            setattr(routes_edited_record, key, value)

        db.commit()

        db.refresh(routes_edited_record)

        routes_edited_record = (
            routes_edited_record.to_dict()
            if hasattr(routes_edited_record, "to_dict")
            else vars(routes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routes_edited_record": routes_edited_record},
    }
    return res


async def delete_routes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routes)
    query = query.filter(and_(models.Routes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routes_deleted = record_to_delete.to_dict()
    else:
        routes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routes_deleted": routes_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_drivers(
    request: Request,
    db: Session,
):

    query = db.query(models.Drivers)

    drivers_all = query.all()
    drivers_all = (
        [new_data.to_dict() for new_data in drivers_all] if drivers_all else drivers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_all": drivers_all},
    }
    return res


async def get_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    drivers_one = query.first()

    drivers_one = (
        (
            drivers_one.to_dict()
            if hasattr(drivers_one, "to_dict")
            else vars(drivers_one)
        )
        if drivers_one
        else drivers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_one": drivers_one},
    }
    return res


async def post_drivers(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrivers,
):
    user_id: Union[int, float] = raw_data.user_id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    full_name: str = raw_data.full_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    license_number: str = raw_data.license_number
    driver_status: str = raw_data.driver_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "email": email,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "vehicle_id": vehicle_id,
        "created_at_dt": created_at_dt,
        "driver_status": driver_status,
        "updated_at_dt": updated_at_dt,
        "license_number": license_number,
    }
    new_drivers = models.Drivers(**record_to_be_added)
    db.add(new_drivers)
    db.commit()
    db.refresh(new_drivers)
    drivers_inserted_record = new_drivers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_inserted_record": drivers_inserted_record},
    }
    return res


async def put_drivers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriversId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    full_name: str = raw_data.full_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    license_number: str = raw_data.license_number
    driver_status: str = raw_data.driver_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))
    drivers_edited_record = query.first()

    if drivers_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "vehicle_id": vehicle_id,
            "created_at_dt": created_at_dt,
            "driver_status": driver_status,
            "updated_at_dt": updated_at_dt,
            "license_number": license_number,
        }.items():
            setattr(drivers_edited_record, key, value)

        db.commit()

        db.refresh(drivers_edited_record)

        drivers_edited_record = (
            drivers_edited_record.to_dict()
            if hasattr(drivers_edited_record, "to_dict")
            else vars(drivers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_edited_record": drivers_edited_record},
    }
    return res


async def put_vehicles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehiclesId,
):
    id: str = raw_data.id
    license_plate: str = raw_data.license_plate
    vehicle_type: str = raw_data.vehicle_type
    capacity_kg: float = raw_data.capacity_kg
    vehicle_status: str = raw_data.vehicle_status
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))
    vehicles_edited_record = query.first()

    if vehicles_edited_record:
        for key, value in {
            "id": id,
            "make": make,
            "year": year,
            "model": model,
            "capacity_kg": capacity_kg,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "license_plate": license_plate,
            "updated_at_dt": updated_at_dt,
            "vehicle_status": vehicle_status,
        }.items():
            setattr(vehicles_edited_record, key, value)

        db.commit()

        db.refresh(vehicles_edited_record)

        vehicles_edited_record = (
            vehicles_edited_record.to_dict()
            if hasattr(vehicles_edited_record, "to_dict")
            else vars(vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_edited_record": vehicles_edited_record},
    }
    return res


async def post_shipments(
    request: Request,
    db: Session,
    raw_data: schemas.PostShipments,
):
    tracking_number: str = raw_data.tracking_number
    shipment_status: str = raw_data.shipment_status
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    recipient_name: str = raw_data.recipient_name
    recipient_contact: str = raw_data.recipient_contact
    package_weight: float = raw_data.package_weight
    package_dimensions: str = raw_data.package_dimensions
    priority: str = raw_data.priority
    scheduled_pickup_dt: str = convert_to_datetime(raw_data.scheduled_pickup_dt)
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    actual_delivery_dt: str = convert_to_datetime(raw_data.actual_delivery_dt)
    proof_of_delivery_url: str = raw_data.proof_of_delivery_url
    notes: str = raw_data.notes
    driver_id: Union[int, float] = raw_data.driver_id
    route_id: Union[int, float] = raw_data.route_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "priority": priority,
        "route_id": route_id,
        "driver_id": driver_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "origin_address": origin_address,
        "package_weight": package_weight,
        "recipient_name": recipient_name,
        "shipment_status": shipment_status,
        "tracking_number": tracking_number,
        "recipient_contact": recipient_contact,
        "actual_delivery_dt": actual_delivery_dt,
        "package_dimensions": package_dimensions,
        "destination_address": destination_address,
        "scheduled_pickup_dt": scheduled_pickup_dt,
        "estimated_delivery_dt": estimated_delivery_dt,
        "proof_of_delivery_url": proof_of_delivery_url,
    }
    new_shipments = models.Shipments(**record_to_be_added)
    db.add(new_shipments)
    db.commit()
    db.refresh(new_shipments)
    shipments_inserted_record = new_shipments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shipments_inserted_record": shipments_inserted_record},
    }
    return res


async def put_shipments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShipmentsId,
):
    id: str = raw_data.id
    tracking_number: str = raw_data.tracking_number
    shipment_status: str = raw_data.shipment_status
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    recipient_name: str = raw_data.recipient_name
    recipient_contact: str = raw_data.recipient_contact
    package_weight: float = raw_data.package_weight
    package_dimensions: str = raw_data.package_dimensions
    priority: str = raw_data.priority
    scheduled_pickup_dt: str = convert_to_datetime(raw_data.scheduled_pickup_dt)
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    actual_delivery_dt: str = convert_to_datetime(raw_data.actual_delivery_dt)
    proof_of_delivery_url: str = raw_data.proof_of_delivery_url
    notes: str = raw_data.notes
    driver_id: Union[int, float] = raw_data.driver_id
    route_id: Union[int, float] = raw_data.route_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Shipments)
    query = query.filter(and_(models.Shipments.id == id))
    shipments_edited_record = query.first()

    if shipments_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "priority": priority,
            "route_id": route_id,
            "driver_id": driver_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "origin_address": origin_address,
            "package_weight": package_weight,
            "recipient_name": recipient_name,
            "shipment_status": shipment_status,
            "tracking_number": tracking_number,
            "recipient_contact": recipient_contact,
            "actual_delivery_dt": actual_delivery_dt,
            "package_dimensions": package_dimensions,
            "destination_address": destination_address,
            "scheduled_pickup_dt": scheduled_pickup_dt,
            "estimated_delivery_dt": estimated_delivery_dt,
            "proof_of_delivery_url": proof_of_delivery_url,
        }.items():
            setattr(shipments_edited_record, key, value)

        db.commit()

        db.refresh(shipments_edited_record)

        shipments_edited_record = (
            shipments_edited_record.to_dict()
            if hasattr(shipments_edited_record, "to_dict")
            else vars(shipments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shipments_edited_record": shipments_edited_record},
    }
    return res


async def delete_shipments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Shipments)
    query = query.filter(and_(models.Shipments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shipments_deleted = record_to_delete.to_dict()
    else:
        shipments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shipments_deleted": shipments_deleted},
    }
    return res


async def delete_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicles_deleted = record_to_delete.to_dict()
    else:
        vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_deleted": vehicles_deleted},
    }
    return res


async def delete_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drivers_deleted = record_to_delete.to_dict()
    else:
        drivers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_deleted": drivers_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """WtQdSpC0O6ReVx6cs5R-5uLb9DepYyrM6_WglhitfCw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjYW1wYWlnbkBtYXlzb24uZGV2IiwgInVzZXJfaWQiOiAiZmJhYjYyYWNkYWIxNDUxNDhlM2M1MjY4MDM2NmFmZTIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMyIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiZmJhYjYyYWNkYWIxNDUxNDhlM2M1MjY4MDM2NmFmZTIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODU0MTIwODcsICJleHBpcnlfdGltZSI6IDE3ODU0MTIwODd9b9LGHJmPgisPMEwyGokdY75Mw3pMTOiTOjDy2DcYq3zNHfeXKB2A-LirwfwqNPatRwmHKtDlaZGdxHRn7P25Bg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_e8ba979ed8f9450fbdfa11aa7d5a60b9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """WtQdSpC0O6ReVx6cs5R-5uLb9DepYyrM6_WglhitfCw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """WtQdSpC0O6ReVx6cs5R-5uLb9DepYyrM6_WglhitfCw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
