from app.models import EC2Instance, EC2Cluster

cluster = EC2Cluster("us-east-1")
srv1 = EC2Instance("i-01", "t3.micro")
srv2 = EC2Instance("i-02", "t3.small")

cluster.register(srv1)  # Register the first instance
cluster.register(srv2)  # Register the second instance
srv1.start()  # Start the first instance


try:
    cluster.register(srv1)  # Attempt to register the first instance again
except ValueError as e:
    print(e)

try:
    cluster.get("i-03")  # Attempt to get an instance that does not exist
except KeyError as e:
    print(e)

try:
    srv2.set_cpu_load(50)  # Attempt to assign load to the second instance which is stopped
except RuntimeError as e:
    print(e)


srv1.set_cpu_load(75)  # Assign load to the first instance which is running
print("Active instances in the cluster:")
for instance in cluster.list_active():
    print(f"ID: {instance.instance_id}, Type: {instance.instance_type}, Status: {instance.status}, CPU: {instance.cpu}%")

print("JSON Serialization:", srv1.to_dict())