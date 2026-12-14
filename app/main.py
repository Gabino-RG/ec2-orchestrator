from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.models import EC2Instance, EC2Cluster

app = FastAPI(title="EC2 Cluster Management API", 
            description="API for managing EC2 instances in a cluster.", 
            version="1.0.0") 
cluster = EC2Cluster("us-east-1")

class InstanceCreate(BaseModel):
    instance_id: str
    instance_type: str

class CpuLoadUpdate(BaseModel): 
    percentage: int

@app.post("/instances", status_code=201)
def create_instance(payload: InstanceCreate) -> dict:
    instance = EC2Instance(payload.instance_id, payload.instance_type)
    try:
        cluster.register(instance)
        return instance.to_dict()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/instances")
def list_instances() -> list[dict]:
    return [instance.to_dict() for instance in cluster.instances.values()]

@app.post("/instances/{instance_id}/start") 
def start_instance(instance_id: str) -> dict:
    try:
        instance = cluster.get(instance_id)
        instance.start()
        return instance.to_dict()
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/instances/{instance_id}/stop")
def stop_instance(instance_id: str) -> dict:
    try:
        instance = cluster.get(instance_id)
        instance.stop()
        return instance.to_dict()
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.patch("/instances/{instance_id}/cpu")
def update_cpu_load(instance_id: str, payload: CpuLoadUpdate) -> dict:
    try:
        instance = cluster.get(instance_id)
        instance.set_cpu_load(payload.percentage)
        return instance.to_dict()
    except KeyError as e:
        raise HTTPException(status_code=404, detail=e.args[0])
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))