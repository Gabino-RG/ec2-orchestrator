from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.models import EC2Instance, EC2Cluster
from contextlib import asynccontextmanager
from app import database as db

import sqlite3

@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    yield

app = FastAPI(title="EC2 Cluster Management API", version="1.0.0", lifespan=lifespan)

class InstanceCreate(BaseModel):
    instance_id: str
    instance_type: str

class CpuLoadUpdate(BaseModel): 
    percentage: int

@app.post("/instances", status_code=201)
def create_instance(payload: InstanceCreate) -> dict:
    instance = EC2Instance(payload.instance_id, payload.instance_type)
    try:
        db.save_instance(instance)
        return instance.to_dict()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail=f"Instance {payload.instance_id} already exists.")

@app.get("/instances")
def list_instances() -> list[dict]:
    return db.get_all_instances()

def _get_instance_or_404(instance_id: str) -> EC2Instance:
    row = db.get_instance_by_id(instance_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Instance {instance_id} not found.")
    return EC2Instance.from_dict(row)

@app.post("/instances/{instance_id}/start") 
def start_instance(instance_id: str) -> dict:
    instance = _get_instance_or_404(instance_id)
    instance.start()
    db.update_instance(instance)
    return instance.to_dict()

@app.post("/instances/{instance_id}/stop")
def stop_instance(instance_id: str) -> dict:
    instance = _get_instance_or_404(instance_id)
    instance.stop()
    db.update_instance(instance)
    return instance.to_dict()

@app.patch("/instances/{instance_id}/cpu")
def update_cpu_load(instance_id: str, payload: CpuLoadUpdate) -> dict:
    try:
        instance = _get_instance_or_404(instance_id)
        instance.set_cpu_load(payload.percentage)
        db.update_instance(instance)
        return instance.to_dict()
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))