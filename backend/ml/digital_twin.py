import simpy
import networkx as nx
import random

class ProcessNode:
    def __init__(self, env, name, capacity, processing_time):
        self.env = env
        self.name = name
        self.capacity = capacity
        self.processing_time = processing_time
        self.resource = simpy.Resource(env, capacity=capacity)
        self.items_processed = 0
        self.wait_times = []

    def process(self, item_name):
        arrival_time = self.env.now
        with self.resource.request() as req:
            yield req
            wait_time = self.env.now - arrival_time
            self.wait_times.append(wait_time)
            
            # Simulate processing
            yield self.env.timeout(random.expovariate(1.0 / self.processing_time))
            self.items_processed += 1

class DigitalTwinSimulation:
    """
    Simulates a 3-stage business process (Supplier -> Manufacturing -> Distribution)
    using SimPy and builds a NetworkX representation for visualization.
    """
    def __init__(self, config: dict):
        self.env = simpy.Environment()
        self.config = config
        
        # Build NetworkX graph for topology
        self.graph = nx.DiGraph()
        
        # Initialize nodes
        self.nodes = {
            'Supplier': ProcessNode(self.env, 'Supplier', config.get('supplier_capacity', 5), config.get('supplier_time', 2)),
            'Manufacturing': ProcessNode(self.env, 'Manufacturing', config.get('mfg_capacity', 3), config.get('mfg_time', 5)),
            'Distribution': ProcessNode(self.env, 'Distribution', config.get('dist_capacity', 4), config.get('dist_time', 3))
        }
        
        # Define edges
        self.graph.add_edge('Supplier', 'Manufacturing')
        self.graph.add_edge('Manufacturing', 'Distribution')
        
        for name, node in self.nodes.items():
            self.graph.add_node(name, capacity=node.capacity, time=node.processing_time)

    def generate_items(self, arrival_rate, total_items):
        for i in range(total_items):
            self.env.process(self.route_item(f"Item_{i}"))
            yield self.env.timeout(random.expovariate(1.0 / arrival_rate))

    def route_item(self, item_name):
        # Supplier stage
        yield self.env.process(self.nodes['Supplier'].process(item_name))
        # Manufacturing stage
        yield self.env.process(self.nodes['Manufacturing'].process(item_name))
        # Distribution stage
        yield self.env.process(self.nodes['Distribution'].process(item_name))

    def run(self, simulation_time: int = 100, arrival_rate: float = 1.5, total_items: int = 200):
        self.env.process(self.generate_items(arrival_rate, total_items))
        self.env.run(until=simulation_time)
        
        results = {}
        for name, node in self.nodes.items():
            avg_wait = sum(node.wait_times) / len(node.wait_times) if node.wait_times else 0
            # Identify bottlenecks: High wait time + high resource utilization
            utilization = node.items_processed / (node.capacity * (simulation_time / node.processing_time)) if node.capacity > 0 else 0
            
            is_bottleneck = avg_wait > 5.0 and utilization > 0.8
            
            results[name] = {
                'processed': node.items_processed,
                'avg_wait_time': round(avg_wait, 2),
                'utilization': round(utilization * 100, 2),
                'status': 'Critical Bottleneck' if is_bottleneck else ('Warning' if avg_wait > 3.0 else 'Healthy')
            }
            
        topology = nx.node_link_data(self.graph)
        return {
            'topology': topology,
            'metrics': results,
            'recommendation': self._generate_recommendation(results)
        }
        
    def _generate_recommendation(self, results):
        bottlenecks = [name for name, data in results.items() if data['status'] == 'Critical Bottleneck']
        if bottlenecks:
            return f"CRITICAL: Increase capacity at {', '.join(bottlenecks)}. Wait times are exceeding thresholds."
        return "Process flow is currently optimal. No immediate structural changes required."
