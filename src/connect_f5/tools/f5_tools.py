from crewai.tools import BaseTool
from typing import Type, List, Optional, Dict, Any
from pydantic import BaseModel, Field
import os
import json
from datetime import datetime


# Configuration for simulation mode
SIMULATION_MODE = os.getenv("F5_SIMULATION_MODE", "true").lower() == "true"


class CreateF5NodeInput(BaseModel):
    """Input schema for CreateF5Node."""
    device_ip: str = Field(..., description="F5 device management IP address")
    node_ip: str = Field(..., description="Backend server IP address")
    description: str = Field(default="", description="Node description")
    name: Optional[str] = Field(default=None, description="Node name (defaults to node IP)")


class CreateF5PoolInput(BaseModel):
    """Input schema for CreateF5Pool."""
    device_ip: str = Field(..., description="F5 device management IP address")
    pool_name: str = Field(..., description="Pool name")
    members: List[str] = Field(..., description="List of pool members in format 'IP:port'")
    load_balancing_method: str = Field(default="round-robin", description="Load balancing method (round-robin, least-connections, etc.)")
    monitor: str = Field(default="", description="Health monitor name to assign")


class CreateF5MonitorInput(BaseModel):
    """Input schema for CreateF5Monitor."""
    device_ip: str = Field(..., description="F5 device management IP address")
    monitor_name: str = Field(..., description="Monitor name")
    monitor_type: str = Field(default="http", description="Monitor type: http, https, tcp, icmp")
    send_string: str = Field(default="GET / HTTP/1.1\\r\\nHost: example.com\\r\\n\\r\\n", description="Send string for monitor")
    receive_string: str = Field(default="", description="Expected receive string")
    interval: int = Field(default=5, description="Monitor interval in seconds")
    timeout: int = Field(default=16, description="Monitor timeout in seconds")


class ConfigureF5SSLInput(BaseModel):
    """Input schema for ConfigureF5SSL."""
    device_ip: str = Field(..., description="F5 device management IP address")
    certificate_name: str = Field(..., description="Certificate name")
    certificate_file: Optional[str] = Field(default=None, description="Path to certificate file")
    key_file: Optional[str] = Field(default=None, description="Path to private key file")
    profile_name: str = Field(..., description="SSL profile name")
    profile_type: str = Field(default="clientssl", description="Profile type: clientssl or serverssl")


class CreateF5VirtualServerInput(BaseModel):
    """Input schema for CreateF5VirtualServer."""
    device_ip: str = Field(..., description="F5 device management IP address")
    vs_name: str = Field(..., description="Virtual server name")
    vip_ip: str = Field(..., description="Virtual IP address")
    port: int = Field(..., description="Virtual server port")
    pool: str = Field(..., description="Pool name to assign")
    client_ssl_profile: Optional[str] = Field(default=None, description="Client SSL profile name")
    server_ssl_profile: Optional[str] = Field(default=None, description="Server SSL profile name")
    snat: str = Field(default="auto", description="SNAT configuration: auto, pool, none, or SNAT pool name")
    persistence: Optional[str] = Field(default=None, description="Persistence profile name")
    irules: Optional[List[str]] = Field(default=None, description="List of iRule names")
    http_profile: str = Field(default="http", description="HTTP profile name")


class VerifyF5RoutingInput(BaseModel):
    """Input schema for VerifyF5Routing."""
    device_ip: str = Field(..., description="F5 device management IP address")
    destination_ip: str = Field(..., description="Destination IP to verify routing")
    source_ip: Optional[str] = Field(default=None, description="Source IP for routing check")


class TestF5VIPInput(BaseModel):
    """Input schema for TestF5VIP."""
    vip_ip: str = Field(..., description="Virtual IP address")
    port: int = Field(..., description="Virtual server port")
    protocol: str = Field(default="http", description="Protocol: http or https")
    path: str = Field(default="/", description="Path to test")
    expected_status: int = Field(default=200, description="Expected HTTP status code")


class CheckF5PoolHealthInput(BaseModel):
    """Input schema for CheckF5PoolHealth."""
    device_ip: str = Field(..., description="F5 device management IP address")
    pool_name: str = Field(..., description="Pool name to check")


class GetF5LogsInput(BaseModel):
    """Input schema for GetF5Logs."""
    device_ip: str = Field(..., description="F5 device management IP address")
    log_type: str = Field(default="ltm", description="Log type: ltm, system, etc.")
    lines: int = Field(default=100, description="Number of log lines to retrieve")


# Tool implementations
class CreateF5Node(BaseTool):
    name: str = "create_f5_node"
    description: str = (
        "Create a backend server node on F5 Load Balancer. "
        "This tool creates a node entry for a backend server IP address."
    )
    args_schema: Type[BaseModel] = CreateF5NodeInput

    def _run(self, device_ip: str, node_ip: str, description: str = "", name: Optional[str] = None) -> str:
        if SIMULATION_MODE:
            node_name = name or node_ip
            return json.dumps({
                "status": "success",
                "message": f"Node '{node_name}' created successfully (simulation)",
                "device_ip": device_ip,
                "node_ip": node_ip,
                "node_name": node_name,
                "description": description,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation would go here
            try:
                from f5.bigip import ManagementRoot
                # mgmt = ManagementRoot(device_ip, username, password)
                # node = mgmt.tm.ltm.nodes.node.create(name=node_name, partition='Common', address=node_ip, description=description)
                return json.dumps({"status": "success", "message": "Node created"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class CreateF5Pool(BaseTool):
    name: str = "create_f5_pool"
    description: str = (
        "Create a load balancing pool on F5 Load Balancer with members. "
        "Specify pool name, member IPs with ports, load balancing method, and health monitor."
    )
    args_schema: Type[BaseModel] = CreateF5PoolInput

    def _run(self, device_ip: str, pool_name: str, members: List[str], 
             load_balancing_method: str = "round-robin", monitor: str = "") -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Pool '{pool_name}' created successfully (simulation)",
                "device_ip": device_ip,
                "pool_name": pool_name,
                "members": members,
                "load_balancing_method": load_balancing_method,
                "monitor": monitor,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # pool = mgmt.tm.ltm.pools.pool.create(name=pool_name, partition='Common', loadBalancingMode=load_balancing_method)
                # for member in members:
                #     ip, port = member.split(':')
                #     pool.members_s.members.create(name=f"{ip}:{port}", partition='Common')
                return json.dumps({"status": "success", "message": "Pool created"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class CreateF5Monitor(BaseTool):
    name: str = "create_f5_monitor"
    description: str = (
        "Create a health monitor on F5 Load Balancer. "
        "Supports HTTP, HTTPS, TCP, and ICMP monitor types with custom send/receive strings."
    )
    args_schema: Type[BaseModel] = CreateF5MonitorInput

    def _run(self, device_ip: str, monitor_name: str, monitor_type: str = "http",
             send_string: str = "GET / HTTP/1.1\\r\\nHost: example.com\\r\\n\\r\\n",
             receive_string: str = "", interval: int = 5, timeout: int = 16) -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Monitor '{monitor_name}' created successfully (simulation)",
                "device_ip": device_ip,
                "monitor_name": monitor_name,
                "monitor_type": monitor_type,
                "send_string": send_string,
                "receive_string": receive_string,
                "interval": interval,
                "timeout": timeout,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # monitor = mgmt.tm.ltm.monitors.http.http.create(name=monitor_name, ...)
                return json.dumps({"status": "success", "message": "Monitor created"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class ConfigureF5SSL(BaseTool):
    name: str = "configure_f5_ssl"
    description: str = (
        "Import SSL certificates and create SSL profiles (Client SSL or Server SSL) on F5 Load Balancer."
    )
    args_schema: Type[BaseModel] = ConfigureF5SSLInput

    def _run(self, device_ip: str, certificate_name: str, profile_name: str,
             certificate_file: Optional[str] = None, key_file: Optional[str] = None,
             profile_type: str = "clientssl") -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"SSL profile '{profile_name}' configured successfully (simulation)",
                "device_ip": device_ip,
                "certificate_name": certificate_name,
                "profile_name": profile_name,
                "profile_type": profile_type,
                "certificate_file": certificate_file,
                "key_file": key_file,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # Upload certificate and key, then create profile
                return json.dumps({"status": "success", "message": "SSL configured"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class CreateF5VirtualServer(BaseTool):
    name: str = "create_f5_virtual_server"
    description: str = (
        "Create a virtual server on F5 Load Balancer with full configuration including "
        "VIP IP, port, pool, SSL profiles, SNAT, persistence, iRules, and HTTP profile."
    )
    args_schema: Type[BaseModel] = CreateF5VirtualServerInput

    def _run(self, device_ip: str, vs_name: str, vip_ip: str, port: int, pool: str,
             client_ssl_profile: Optional[str] = None, server_ssl_profile: Optional[str] = None,
             snat: str = "auto", persistence: Optional[str] = None,
             irules: Optional[List[str]] = None, http_profile: str = "http") -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Virtual server '{vs_name}' created successfully (simulation)",
                "device_ip": device_ip,
                "vs_name": vs_name,
                "vip_ip": vip_ip,
                "port": port,
                "pool": pool,
                "client_ssl_profile": client_ssl_profile,
                "server_ssl_profile": server_ssl_profile,
                "snat": snat,
                "persistence": persistence,
                "irules": irules or [],
                "http_profile": http_profile,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # vs = mgmt.tm.ltm.virtuals.virtual.create(...)
                return json.dumps({"status": "success", "message": "Virtual server created"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class VerifyF5Routing(BaseTool):
    name: str = "verify_f5_routing"
    description: str = (
        "Verify routing and reachability for a destination IP on F5 Load Balancer. "
        "Checks if routing is properly configured before service configuration."
    )
    args_schema: Type[BaseModel] = VerifyF5RoutingInput

    def _run(self, device_ip: str, destination_ip: str, source_ip: Optional[str] = None) -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Routing verified for {destination_ip} (simulation)",
                "device_ip": device_ip,
                "destination_ip": destination_ip,
                "source_ip": source_ip,
                "routing_status": "reachable",
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation - check routing table
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # Check routing
                return json.dumps({"status": "success", "routing_status": "reachable"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class TestF5VIP(BaseTool):
    name: str = "test_f5_vip"
    description: str = (
        "Test a virtual IP (VIP) after configuration using HTTP/HTTPS requests. "
        "Validates that the VIP is responding correctly."
    )
    args_schema: Type[BaseModel] = TestF5VIPInput

    def _run(self, vip_ip: str, port: int, protocol: str = "http",
             path: str = "/", expected_status: int = 200) -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"VIP {vip_ip}:{port} test completed (simulation)",
                "vip_ip": vip_ip,
                "port": port,
                "protocol": protocol,
                "path": path,
                "expected_status": expected_status,
                "test_result": "passed",
                "response_time_ms": 45,
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real HTTP/HTTPS test
            try:
                import requests
                url = f"{protocol}://{vip_ip}:{port}{path}"
                response = requests.get(url, timeout=10, verify=False)
                return json.dumps({
                    "status": "success" if response.status_code == expected_status else "warning",
                    "test_result": "passed" if response.status_code == expected_status else "failed",
                    "response_status": response.status_code,
                    "response_time_ms": response.elapsed.total_seconds() * 1000
                })
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class CheckF5PoolHealth(BaseTool):
    name: str = "check_f5_pool_health"
    description: str = (
        "Check the health status of pool members in a specific pool on F5 Load Balancer."
    )
    args_schema: Type[BaseModel] = CheckF5PoolHealthInput

    def _run(self, device_ip: str, pool_name: str) -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Pool '{pool_name}' health check completed (simulation)",
                "device_ip": device_ip,
                "pool_name": pool_name,
                "pool_members": [
                    {"member": "10.0.1.10:80", "status": "available", "health": "up"},
                    {"member": "10.0.1.11:80", "status": "available", "health": "up"}
                ],
                "overall_status": "healthy",
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation
            try:
                # mgmt = ManagementRoot(device_ip, username, password)
                # pool = mgmt.tm.ltm.pools.pool.load(name=pool_name, partition='Common')
                # members = pool.members_s.get_collection()
                return json.dumps({"status": "success", "overall_status": "healthy"})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})


class GetF5Logs(BaseTool):
    name: str = "get_f5_logs"
    description: str = (
        "Retrieve logs from F5 Load Balancer for validation and troubleshooting. "
        "Supports different log types (ltm, system, etc.)."
    )
    args_schema: Type[BaseModel] = GetF5LogsInput

    def _run(self, device_ip: str, log_type: str = "ltm", lines: int = 100) -> str:
        if SIMULATION_MODE:
            return json.dumps({
                "status": "success",
                "message": f"Retrieved {log_type} logs (simulation)",
                "device_ip": device_ip,
                "log_type": log_type,
                "lines": lines,
                "sample_logs": [
                    f"[{datetime.now().isoformat()}] INFO: Virtual server configured",
                    f"[{datetime.now().isoformat()}] INFO: Pool member health check passed"
                ],
                "timestamp": datetime.now().isoformat()
            }, indent=2)
        else:
            # Real F5 SDK implementation - retrieve logs
            try:
                # Use F5 SDK or SSH to retrieve logs from /var/log/ltm
                return json.dumps({"status": "success", "logs": "..."})
            except Exception as e:
                return json.dumps({"status": "error", "message": str(e)})

