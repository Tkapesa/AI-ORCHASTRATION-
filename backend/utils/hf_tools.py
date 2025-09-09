from huggingface_hub import HfApi
from typing import List
import logging

def search_hf_models(keyword: str) -> List[str]:
    """
    Search HuggingFace models based on a keyword using huggingface_hub.
    Returns the top 3 model IDs as a list.
    
    Args:
        keyword (str): The search keyword
        
    Returns:
        List[str]: List of top 3 model IDs
    """
    try:
        # Initialize HuggingFace API client
        api = HfApi()
        
        # Search for models with the keyword
        models = api.list_models(
            search=keyword,
            sort="downloads",
            direction=-1,  # Descending order (most downloads first)
            limit=10  # Get more to filter better
        )
        
        # Extract model IDs and limit to top 3
        model_ids = []
        for model in models:
            if len(model_ids) >= 3:
                break
            model_ids.append(model.modelId)
        
        # Ensure we have at least 3 models (pad with defaults if needed)
        if len(model_ids) < 3:
            default_models = [
                "bert-base-uncased",
                "gpt2",
                "microsoft/DialoGPT-medium"
            ]
            for default_model in default_models:
                if default_model not in model_ids and len(model_ids) < 3:
                    model_ids.append(default_model)
        
        return model_ids[:3]  # Return exactly 3 models
        
    except Exception as e:
        logging.error(f"Error searching HuggingFace models: {e}")
        # Return fallback model IDs if API fails
        return [
            "bert-base-uncased",
            "gpt2",
            "microsoft/DialoGPT-medium"
        ]
