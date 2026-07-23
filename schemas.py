from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Drivers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    vehicle_id: Optional[Union[int, float]]=None
    full_name: str
    email: str
    phone: Optional[str]=None
    license_number: Optional[str]=None
    driver_status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDrivers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    vehicle_id: Optional[Union[int, float]]=None
    full_name: str
    email: str
    phone: Optional[str]=None
    license_number: Optional[str]=None
    driver_status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Routes(BaseModel):
    route_name: str
    stops: Optional[str]=None
    total_distance_km: Optional[float]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    assigned_date_dt: Optional[Any]=None
    route_status: str
    driver_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRoutes(BaseModel):
    route_name: str
    stops: Optional[str]=None
    total_distance_km: Optional[float]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    assigned_date_dt: Optional[Any]=None
    route_status: str
    driver_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Shipments(BaseModel):
    tracking_number: str
    shipment_status: str
    origin_address: str
    destination_address: str
    recipient_name: str
    recipient_contact: str
    package_weight: Optional[float]=None
    package_dimensions: Optional[str]=None
    priority: str
    scheduled_pickup_dt: Optional[Any]=None
    estimated_delivery_dt: Optional[Any]=None
    actual_delivery_dt: Optional[Any]=None
    proof_of_delivery_url: Optional[str]=None
    notes: Optional[str]=None
    driver_id: Optional[Union[int, float]]=None
    route_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShipments(BaseModel):
    tracking_number: str
    shipment_status: str
    origin_address: str
    destination_address: str
    recipient_name: str
    recipient_contact: str
    package_weight: Optional[float]=None
    package_dimensions: Optional[str]=None
    priority: str
    scheduled_pickup_dt: Optional[Any]=None
    estimated_delivery_dt: Optional[Any]=None
    actual_delivery_dt: Optional[Any]=None
    proof_of_delivery_url: Optional[str]=None
    notes: Optional[str]=None
    driver_id: Optional[Union[int, float]]=None
    route_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Vehicles(BaseModel):
    license_plate: str
    vehicle_type: str
    capacity_kg: Optional[float]=None
    vehicle_status: str
    make: Optional[str]=None
    model: Optional[str]=None
    year: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVehicles(BaseModel):
    license_plate: str
    vehicle_type: str
    capacity_kg: Optional[float]=None
    vehicle_status: str
    make: Optional[str]=None
    model: Optional[str]=None
    year: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicles(BaseModel):
    license_plate: str = Field(..., max_length=50)
    vehicle_type: str = Field(..., max_length=50)
    capacity_kg: Optional[Any]=None
    vehicle_status: str = Field(..., max_length=50)
    make: Optional[str]=None
    model: Optional[str]=None
    year: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutes(BaseModel):
    route_name: str = Field(..., max_length=255)
    stops: Optional[str]=None
    total_distance_km: Optional[Any]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    assigned_date_dt: Optional[str]=None
    route_status: str = Field(..., max_length=50)
    driver_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutesId(BaseModel):
    id: str = Field(..., max_length=100)
    route_name: str = Field(..., max_length=255)
    stops: Optional[str]=None
    total_distance_km: Optional[Any]=None
    estimated_duration_minutes: Optional[Union[int, float]]=None
    assigned_date_dt: Optional[str]=None
    route_status: str = Field(..., max_length=50)
    driver_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrivers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    vehicle_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    license_number: Optional[str]=None
    driver_status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriversId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    vehicle_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    license_number: Optional[str]=None
    driver_status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehiclesId(BaseModel):
    id: str = Field(..., max_length=100)
    license_plate: str = Field(..., max_length=50)
    vehicle_type: str = Field(..., max_length=50)
    capacity_kg: Optional[Any]=None
    vehicle_status: str = Field(..., max_length=50)
    make: Optional[str]=None
    model: Optional[str]=None
    year: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShipments(BaseModel):
    tracking_number: str = Field(..., max_length=100)
    shipment_status: str = Field(..., max_length=50)
    origin_address: str = Field(..., max_length=100)
    destination_address: str = Field(..., max_length=100)
    recipient_name: str = Field(..., max_length=255)
    recipient_contact: str = Field(..., max_length=100)
    package_weight: Optional[Any]=None
    package_dimensions: Optional[str]=None
    priority: str = Field(..., max_length=50)
    scheduled_pickup_dt: Optional[str]=None
    estimated_delivery_dt: Optional[str]=None
    actual_delivery_dt: Optional[str]=None
    proof_of_delivery_url: Optional[str]=None
    notes: Optional[str]=None
    driver_id: Optional[Union[int, float]]=None
    route_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShipmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    tracking_number: str = Field(..., max_length=100)
    shipment_status: str = Field(..., max_length=50)
    origin_address: str = Field(..., max_length=100)
    destination_address: str = Field(..., max_length=100)
    recipient_name: str = Field(..., max_length=255)
    recipient_contact: str = Field(..., max_length=100)
    package_weight: Optional[Any]=None
    package_dimensions: Optional[str]=None
    priority: str = Field(..., max_length=50)
    scheduled_pickup_dt: Optional[str]=None
    estimated_delivery_dt: Optional[str]=None
    actual_delivery_dt: Optional[str]=None
    proof_of_delivery_url: Optional[str]=None
    notes: Optional[str]=None
    driver_id: Optional[Union[int, float]]=None
    route_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetShipmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_shipments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutesIdQueryParams(BaseModel):
    """Query parameter validation for get_routes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriversIdQueryParams(BaseModel):
    """Query parameter validation for get_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShipmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shipments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriversIdQueryParams(BaseModel):
    """Query parameter validation for delete_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
