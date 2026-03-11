"""
Graph-Based Fraud Detection
----------------------------
Detects fraud rings and suspicious patterns using network analysis.

Creates a transaction graph with:
- Nodes: Card ID, Device ID, Merchant ID
- Edges: Transaction relationships

Uses graph metrics to identify suspicious patterns.
"""

import pandas as pd
import numpy as np
import networkx as nx
from typing import Dict, List, Tuple, Optional
import joblib


class TransactionGraphBuilder:
    """
    Builds a transaction network graph for fraud detection.
    
    Since the Kaggle dataset is anonymized, we create synthetic IDs
    based on PCA components for demonstration purposes.
    """
    
    def __init__(self):
        """Initialize graph builder."""
        self.graph = nx.Graph()
        self.node_types = {}
        self.edge_attributes = {}
        
    def _create_synthetic_ids(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create synthetic Card, Device, and Merchant IDs.
        
        In production, use actual identifiers.
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            DataFrame with ID columns
        """
        df = df.copy()
        
        # Create synthetic Card IDs (based on V1-V3)
        df['Card_ID'] = 'CARD_' + (
            (df['V1'] * 100).astype(int).astype(str) + '_' +
            (df['V2'] * 100).astype(int).astype(str)
        )
        
        # Create synthetic Device IDs (based on V4-V6)
        df['Device_ID'] = 'DEV_' + (
            (df['V4'] * 100).astype(int).astype(str) + '_' +
            (df['V5'] * 100).astype(int).astype(str)
        )
        
        # Create synthetic Merchant IDs (based on V7-V9)
        df['Merchant_ID'] = 'MERCH_' + (
            (df['V7'] * 100).astype(int).astype(str) + '_' +
            (df['V8'] * 100).astype(int).astype(str)
        )
        
        return df
    
    def build_graph(self, df: pd.DataFrame, include_fraud_edges: bool = False):
        """
        Build transaction graph from data.
        
        Args:
            df: Transaction DataFrame with Class column
            include_fraud_edges: Whether to include fraud transactions in graph
        """
        print("\nBuilding transaction graph...")
        
        # Create synthetic IDs
        df = self._create_synthetic_ids(df)
        
        # Filter by fraud status if needed
        if not include_fraud_edges:
            df = df[df['Class'] == 0]
            print(f"Building graph from {len(df)} legitimate transactions")
        else:
            print(f"Building graph from {len(df)} transactions")
        
        # Add nodes and edges
        for idx, row in df.iterrows():
            card_id = row['Card_ID']
            device_id = row['Device_ID']
            merchant_id = row['Merchant_ID']
            amount = row['Amount']
            is_fraud = row['Class']
            
            # Add nodes
            if card_id not in self.graph:
                self.graph.add_node(card_id, node_type='card', fraud_count=0)
                self.node_types[card_id] = 'card'
            
            if device_id not in self.graph:
                self.graph.add_node(device_id, node_type='device', fraud_count=0)
                self.node_types[device_id] = 'device'
            
            if merchant_id not in self.graph:
                self.graph.add_node(merchant_id, node_type='merchant', fraud_count=0)
                self.node_types[merchant_id] = 'merchant'
            
            # Increment fraud count if fraud
            if is_fraud:
                self.graph.nodes[card_id]['fraud_count'] += 1
                self.graph.nodes[device_id]['fraud_count'] += 1
                self.graph.nodes[merchant_id]['fraud_count'] += 1
            
            # Add edges (card-device, card-merchant, device-merchant)
            edges = [
                (card_id, device_id),
                (card_id, merchant_id),
                (device_id, merchant_id)
            ]
            
            for edge in edges:
                if self.graph.has_edge(*edge):
                    # Increment transaction count
                    self.graph[edge[0]][edge[1]]['weight'] += 1
                    self.graph[edge[0]][edge[1]]['total_amount'] += amount
                    if is_fraud:
                        self.graph[edge[0]][edge[1]]['fraud_count'] += 1
                else:
                    # Add new edge
                    self.graph.add_edge(
                        edge[0],
                        edge[1],
                        weight=1,
                        total_amount=amount,
                        fraud_count=1 if is_fraud else 0
                    )
        
        print(f"Graph built: {self.graph.number_of_nodes()} nodes, "
              f"{self.graph.number_of_edges()} edges")
        
        return self
    
    def get_graph(self) -> nx.Graph:
        """Return the built graph."""
        return self.graph


class GraphFraudDetector:
    """
    Detects fraud using graph analysis metrics.
    """
    
    def __init__(self):
        """Initialize graph fraud detector."""
        self.graph_builder = TransactionGraphBuilder()
        self.graph = None
        self.node_scores = {}
        
    def fit(self, df: pd.DataFrame):
        """
        Build graph and calculate node metrics.
        
        Args:
            df: Training DataFrame
        """
        # Build graph (exclude fraud edges for clean network)
        self.graph_builder.build_graph(df, include_fraud_edges=False)
        self.graph = self.graph_builder.get_graph()
        
        # Calculate graph metrics
        self._calculate_node_metrics()
        
        return self
    
    def _calculate_node_metrics(self):
        """Calculate various graph metrics for each node."""
        print("\nCalculating graph metrics...")
        
        # Degree centrality (number of connections)
        degree_centrality = nx.degree_centrality(self.graph)
        
        # PageRank (importance based on connections)
        pagerank = nx.pagerank(self.graph, weight='weight')
        
        # Community detection (Louvain method approximation using greedy modularity)
        communities = nx.community.greedy_modularity_communities(self.graph)
        
        # Create community mapping
        community_map = {}
        for i, community in enumerate(communities):
            for node in community:
                community_map[node] = i
        
        # Calculate community sizes
        community_sizes = {}
        for node, comm_id in community_map.items():
            community_sizes[comm_id] = community_sizes.get(comm_id, 0) + 1
        
        # Store metrics for each node
        for node in self.graph.nodes():
            degree = self.graph.degree(node, weight='weight')
            
            self.node_scores[node] = {
                'degree': degree,
                'degree_centrality': degree_centrality.get(node, 0),
                'pagerank': pagerank.get(node, 0),
                'community_id': community_map.get(node, -1),
                'community_size': community_sizes.get(community_map.get(node, -1), 0),
                'fraud_count': self.graph.nodes[node].get('fraud_count', 0)
            }
        
        print(f"Calculated metrics for {len(self.node_scores)} nodes")
        print(f"Detected {len(communities)} communities")
    
    def get_node_risk_score(self, node_id: str) -> float:
        """
        Calculate risk score for a specific node.
        
        Args:
            node_id: Node identifier
            
        Returns:
            Risk score (0-1 range)
        """
        if node_id not in self.node_scores:
            return 0.5  # Unknown node, medium risk
        
        metrics = self.node_scores[node_id]
        
        # Risk factors:
        # 1. High degree centrality (hub) = potentially risky
        # 2. High PageRank = influential node
        # 3. Large community = potential fraud ring
        # 4. Historical fraud count
        
        risk_score = (
            metrics['degree_centrality'] * 0.25 +
            metrics['pagerank'] * 100 * 0.25 +  # Scale PageRank
            min(metrics['community_size'] / 100, 1.0) * 0.25 +
            min(metrics['fraud_count'] / 10, 1.0) * 0.25
        )
        
        return min(risk_score, 1.0)
    
    def get_transaction_graph_score(
        self,
        card_id: str,
        device_id: str,
        merchant_id: str
    ) -> Dict[str, float]:
        """
        Calculate graph-based risk score for a transaction.
        
        Args:
            card_id: Card identifier
            device_id: Device identifier
            merchant_id: Merchant identifier
            
        Returns:
            Dictionary with graph scores
        """
        card_risk = self.get_node_risk_score(card_id)
        device_risk = self.get_node_risk_score(device_id)
        merchant_risk = self.get_node_risk_score(merchant_id)
        
        # Combined risk score (weighted average)
        combined_risk = (
            card_risk * 0.4 +
            device_risk * 0.3 +
            merchant_risk * 0.3
        )
        
        # Check for suspicious patterns
        # Pattern 1: All three nodes in same large community (fraud ring)
        same_community = False
        if (card_id in self.node_scores and 
            device_id in self.node_scores and 
            merchant_id in self.node_scores):
            
            card_comm = self.node_scores[card_id]['community_id']
            device_comm = self.node_scores[device_id]['community_id']
            merchant_comm = self.node_scores[merchant_id]['community_id']
            
            if card_comm == device_comm == merchant_comm:
                same_community = True
                combined_risk = min(combined_risk * 1.5, 1.0)  # Boost risk
        
        return {
            'card_risk': card_risk,
            'device_risk': device_risk,
            'merchant_risk': merchant_risk,
            'graph_risk_score': combined_risk,
            'fraud_ring_detected': same_community
        }
    
    def analyze_transaction(self, row: pd.Series) -> Dict[str, float]:
        """
        Analyze a single transaction using graph features.
        
        Args:
            row: Transaction row with features
            
        Returns:
            Dictionary with graph analysis results
        """
        # Create synthetic IDs
        df_temp = pd.DataFrame([row])
        df_temp = self.graph_builder._create_synthetic_ids(df_temp)
        
        card_id = df_temp.iloc[0]['Card_ID']
        device_id = df_temp.iloc[0]['Device_ID']
        merchant_id = df_temp.iloc[0]['Merchant_ID']
        
        return self.get_transaction_graph_score(card_id, device_id, merchant_id)
    
    def get_graph_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract graph-based features for all transactions.
        
        Args:
            df: Transaction DataFrame
            
        Returns:
            DataFrame with graph features
        """
        print("\nExtracting graph features...")
        
        df = self.graph_builder._create_synthetic_ids(df)
        
        graph_features = []
        for _, row in df.iterrows():
            scores = self.get_transaction_graph_score(
                row['Card_ID'],
                row['Device_ID'],
                row['Merchant_ID']
            )
            graph_features.append(scores)
        
        # Convert to DataFrame
        graph_df = pd.DataFrame(graph_features)
        
        # Combine with original data
        result_df = pd.concat([df.reset_index(drop=True), graph_df], axis=1)
        
        # Drop synthetic ID columns
        result_df = result_df.drop(['Card_ID', 'Device_ID', 'Merchant_ID'], axis=1)
        
        print(f"Added {len(graph_df.columns)} graph features")
        
        return result_df
    
    def save(self, filepath: str):
        """Save the graph detector."""
        joblib.dump(self, filepath)
        print(f"Graph detector saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'GraphFraudDetector':
        """Load the graph detector."""
        return joblib.load(filepath)
