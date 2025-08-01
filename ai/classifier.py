import ollama
import json
from typing import Dict, List, Any
from config.labels import LABEL_COLORS


def classify_email(email_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Classify an email using Llama 3 model and return appropriate label.
    
    Args:
        email_data: Dictionary containing email data in format:
                   {id, subject, sender, snippet, isLabelled}
    
    Returns:
        Dictionary containing classification result:
        {
            "email_id": str,
            "suggested_label": str,
            "confidence": float,
            "reasoning": str
        }
    """
    
    # Get available labels
    available_labels = list(LABEL_COLORS.keys())
    
    # Create the prompt for Llama 3
    prompt = f"""
You are an expert email classifier. Your task is to classify emails into one of the predefined categories based on the subject, sender, and content snippet.

Email to classify:
- Subject: {email_data.get('subject', 'No Subject')}
- Sender: {email_data.get('sender', 'Unknown Sender')}
- Content Snippet: {email_data.get('snippet', 'No content available')}

Available Categories:
{chr(10).join(available_labels)}

Please analyze the email and classify it into the most appropriate category. Consider:
1. The sender's domain and organization
2. The subject line keywords
3. The content context and purpose
4. The overall intent of the email

Respond ONLY with a valid JSON object in this exact format:
{{
    "suggested_label": "exact_category_name_from_list",
    "confidence": 0.85,
    "reasoning": "brief explanation of why this category was chosen"
}}

Make sure the suggested_label is exactly one of the categories from the list above.
"""

    try:
        # Call Llama 3 through Ollama
        response = ollama.chat(
            model='llama3',
            messages=[
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
        )
        
        # Extract the response content
        response_content = response['message']['content'].strip()
        
        # Try to parse the JSON response
        try:
            classification_result = json.loads(response_content)
            
            # Validate that the suggested label is in our available labels
            if classification_result.get('suggested_label') not in available_labels:
                # Fallback to a default category if the model returns an invalid label
                classification_result['suggested_label'] = "Clutter/Ignore & Unsubscribe Later"
                classification_result['confidence'] = 0.3
                classification_result['reasoning'] = "Failed to classify properly, using default category"
            
        except json.JSONDecodeError:
            # If JSON parsing fails, return a default classification
            classification_result = {
                "suggested_label": "Clutter/Ignore & Unsubscribe Later",
                "confidence": 0.1,
                "reasoning": "Unable to parse model response, using default category"
            }
        
        # Add email ID to the result
        classification_result['email_id'] = email_data.get('id', 'unknown')
        
        return classification_result
        
    except Exception as e:
        # Handle any errors with the model or API
        return {
            "email_id": email_data.get('id', 'unknown'),
            "suggested_label": "Clutter/Ignore & Unsubscribe Later",
            "confidence": 0.0,
            "reasoning": f"Error occurred during classification: {str(e)}"
        }


def classify_multiple_emails(emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Classify multiple emails using Llama 3 model.
    
    Args:
        emails: List of email dictionaries in format from fetch.py
    
    Returns:
        List of classification results
    """
    results = []
    
    for email in emails:
        # Skip already labelled emails if desired
        if email.get('isLabelled', False):
            continue
            
        classification = classify_email(email)
        results.append(classification)
    
    return results


def get_label_color_info(label: str) -> Dict[str, str]:
    """
    Get color information for a specific label.
    
    Args:
        label: The label name
    
    Returns:
        Dictionary containing backgroundColor and textColor
    """
    return LABEL_COLORS.get(label, {
        "backgroundColor": "#F5F5F5",
        "textColor": "#000000"
    })


def get_available_labels() -> List[str]:
    """
    Get list of all available labels.
    
    Returns:
        List of available label names
    """
    return list(LABEL_COLORS.keys())