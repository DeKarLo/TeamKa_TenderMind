import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
from app.config import settings

class SearchService:
    """Handles semantic search for suppliers"""
    
    def __init__(self):
        self.model = None
        self.lot_embeddings = None
        self.supplier_bins = None
        self.suppliers_df = None
        
    def initialize(self):
        """Load model and data"""
        print("Loading SentenceTransformer model...")
        self.model = SentenceTransformer(settings.MODEL_NAME)
        
        print("Loading embeddings...")
        data = np.load(f"{settings.DATA_DIR}/tenders_index.npz", allow_pickle=True)
        self.lot_embeddings = data['lot_embeddings']
        self.supplier_bins = data['supplier_bins']
        
        print("Loading supplier data...")
        self.suppliers_df = pd.read_csv(
            f"{settings.DATA_DIR}/supplier.csv",
            encoding="utf-8-sig"
        )
        
        # Normalize BIN column
        self.suppliers_df['bin'] = self.suppliers_df['bin'].apply(self._normalize_bin)
        
        print("Initialization complete!")
    
    @staticmethod
    def _normalize_bin(x):
        """Normalize BIN value to string format"""
        if pd.isna(x):
            return ""
        s = str(x)
        if '.' in s:
            s = s.split('.')[0]
        s = s.replace(',', '')
        return s
    
    def search_supplier_bins(self, query: str, top_k: int = 5) -> List[str]:
        """
        Search for supplier BINs using semantic search
        
        Args:
            query: Search query in natural language
            top_k: Number of results to return
            
        Returns:
            List of supplier BINs
        """
        if self.model is None:
            raise RuntimeError("SearchService not initialized. Call initialize() first.")
        
        # Encode the query
        query_embedding = self.model.encode([query])[0]
        
        # Calculate cosine similarities
        similarities = np.dot(self.lot_embeddings, query_embedding) / (
            np.linalg.norm(self.lot_embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Return corresponding BINs
        return [str(self.supplier_bins[i]) for i in top_indices]
    
    def get_supplier_data(self, bin_value: str) -> pd.Series:
        """Get supplier data by BIN"""
        if self.suppliers_df is None:
            raise RuntimeError("SearchService not initialized. Call initialize() first.")
        
        normalized_bin = self._normalize_bin(bin_value)
        supplier = self.suppliers_df[self.suppliers_df['bin'] == normalized_bin]
        
        if supplier.empty:
            raise ValueError(f"Supplier with BIN {bin_value} not found")
        
        return supplier.iloc[0]

# Global instance
search_service = SearchService()
