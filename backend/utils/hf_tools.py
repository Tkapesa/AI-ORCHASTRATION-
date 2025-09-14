import os
from huggingface_hub import HfApi
from typing import List
import logging

def search_hf_models(keyword: str) -> List[str]:
    """
    Search HuggingFace models based on a keyword using huggingface_hub.
    Returns the top models based on downloads.
    Uses HuggingFace API token if available for higher rate limits.
    
    Args:
        keyword (str): The search keyword
        
    Returns:
        List[str]: List of model IDs
    """
    try:
        # Get API token from environment
        hf_token = os.getenv("HUGGINGFACE_API_TOKEN")
        max_results = int(os.getenv("HUGGINGFACE_MAX_RESULTS", "5"))
        
        # Initialize HuggingFace API client
        if hf_token and hf_token != "your_huggingface_token_here":
            api = HfApi(token=hf_token)
            logging.info("Using authenticated HuggingFace API access")
        else:
            api = HfApi()
            logging.warning("Using unauthenticated HuggingFace API access (rate limited)")
        
        # Search for models with the keyword
        models = api.list_models(
            search=keyword,
            sort="downloads",
            direction=-1,  # Descending order (most downloads first)
            limit=max_results * 2  # Get more to filter better
        )
        
        # Extract model IDs
        model_ids = []
        for model in models:
            if len(model_ids) >= max_results:
                break
            model_ids.append(model.modelId)
        
        # Ensure we have at least some models (pad with defaults if needed)
        if len(model_ids) < 3:
            default_models = [
                "bert-base-uncased",
                "gpt2",
                "microsoft/DialoGPT-medium",
                "distilbert-base-uncased",
                "roberta-base"
            ]
            for default_model in default_models:
                if default_model not in model_ids and len(model_ids) < max_results:
                    model_ids.append(default_model)
        
        logging.info(f"Found {len(model_ids)} HuggingFace models for keyword: {keyword}")
        return model_ids[:max_results]
        
    except Exception as e:
        logging.error(f"Error searching HuggingFace models: {e}")
        # Return fallback model IDs if API fails
        fallback_models = [
            "bert-base-uncased",
            "gpt2",
            "microsoft/DialoGPT-medium"
        ]
        logging.info(f"Returning fallback models for keyword: {keyword}")
        return fallback_models
