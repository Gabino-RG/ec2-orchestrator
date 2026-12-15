class EC2Instance:
    def __init__(self, instance_id: str, instance_type: str) -> None:
        self.instance_id = instance_id
        self.instance_type = instance_type
        self.status = "stopped"  # Initial state of the instance
        self.cpu = 0  # Processing cycles counter
    
    @classmethod
    def from_dict(cls, data: dict) -> "EC2Instance":
        instance = cls(instance_id=data["instance_id"], instance_type=data["instance_type"])
        instance.status = data["status"]
        instance.cpu = data["cpu"]
        return instance
    
    def stop(self) -> None:
        if self.status == "stopped":
            return  # Do nothing if already stopped
        self.status = "stopped"
        self.cpu = 0  # CPU off
    
    def start(self) -> None:
        if self.status == "running":
            return  # Do nothing if already running
        self.status = "running"
        self.cpu = 5  # Initial CPU
    
    def set_cpu_load(self, percentage: int) -> None:
        if self.status != "running":
            raise RuntimeError("Cannot assign load to an instance that is not running.")
        if percentage < 0 or percentage > 100:
            raise ValueError("Load percentage must be between 0 and 100.")
        self.cpu = percentage
    
    def to_dict(self) -> dict:
        return {
            "instance_id": self.instance_id,
            "instance_type": self.instance_type,
            "status": self.status,
            "cpu": self.cpu
        }
class EC2Cluster:
    def __init__(self, region_name: str) -> None:
        self.region_name = region_name
        self.instances: dict[str, EC2Instance] = {}
    
    def register(self, instance: EC2Instance) -> None:
        if instance.instance_id in self.instances:
            raise ValueError(f"Instance {instance.instance_id} is already registered in the cluster.")
        self.instances[instance.instance_id] = instance
    
    def get(self, instance_id: str) -> EC2Instance:
        if instance_id in self.instances:
            return self.instances[instance_id]
        raise KeyError(f"Instance with ID {instance_id} was not found in the cluster.")
    
    def list_active(self) -> list[EC2Instance]:
        return [inst for inst in self.instances.values() if inst.status == "running"]
