import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.labels import LABEL_COLORS


def get_existing_labels(service):
    """
    Get all existing labels from Gmail account.
    
    Args:
        service: Authenticated Gmail service object
    
    Returns:
        Dictionary mapping label names to label objects
    """
    try:
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        
        # Create a dictionary for easy lookup
        label_dict = {}
        for label in labels:
            label_dict[label['name']] = label
        
        return label_dict
    
    except Exception as error:
        print(f'An error occurred while fetching labels: {error}')
        return {}


def create_label(service, label_name, background_color, text_color):
    """
    Create a single label in Gmail with specified colors.
    
    Args:
        service: Authenticated Gmail service object
        label_name: Name of the label to create
        background_color: Hex color code for background (e.g., "#FF0000")
        text_color: Hex color code for text (e.g., "#FFFFFF")
    
    Returns:
        Created label object or None if failed
    """
    try:
        label_object = {
            'name': label_name,
            'messageListVisibility': 'show',
            'labelListVisibility': 'labelShow',
            'color': {
                'backgroundColor': background_color,
                'textColor': text_color
            }
        }
        
        created_label = service.users().labels().create(
            userId='me',
            body=label_object
        ).execute()
        
        print(f'Created label: {label_name}')
        return created_label
    
    except Exception as error:
        print(f'An error occurred while creating label "{label_name}": {error}')
        return None


def update_label_colors(service, label_id, background_color, text_color):
    """
    Update the colors of an existing label.
    
    Args:
        service: Authenticated Gmail service object
        label_id: ID of the label to update
        background_color: Hex color code for background
        text_color: Hex color code for text
    
    Returns:
        Updated label object or None if failed
    """
    try:
        label_object = {
            'color': {
                'backgroundColor': background_color,
                'textColor': text_color
            }
        }
        
        updated_label = service.users().labels().patch(
            userId='me',
            id=label_id,
            body=label_object
        ).execute()
        
        return updated_label
    
    except Exception as error:
        print(f'An error occurred while updating label colors: {error}')
        return None


def create_all_labels(service, force_update_colors=False):
    """
    Create all labels defined in config/labels.py that don't already exist.
    Optionally update colors for existing labels.
    
    Args:
        service: Authenticated Gmail service object
        force_update_colors: If True, update colors for existing labels
    
    Returns:
        Dictionary with creation/update results
    """
    existing_labels = get_existing_labels(service)
    results = {
        'created': [],
        'updated': [],
        'skipped': [],
        'failed': []
    }
    
    for label_name, color_config in LABEL_COLORS.items():
        background_color = color_config['backgroundColor']
        text_color = color_config['textColor']
        
        if label_name in existing_labels:
            if force_update_colors:
                # Update existing label colors
                label_id = existing_labels[label_name]['id']
                updated_label = update_label_colors(
                    service, label_id, background_color, text_color
                )
                if updated_label:
                    results['updated'].append(label_name)
                    print(f'Updated colors for label: {label_name}')
                else:
                    results['failed'].append(label_name)
            else:
                results['skipped'].append(label_name)
                print(f'Label already exists: {label_name}')
        else:
            # Create new label
            created_label = create_label(
                service, label_name, background_color, text_color
            )
            if created_label:
                results['created'].append(label_name)
            else:
                results['failed'].append(label_name)
    
    return results


def apply_label_to_email(service, email_id, label_name):
    """
    Apply a specific label to an email.
    
    Args:
        service: Authenticated Gmail service object
        email_id: ID of the email to label
        label_name: Name of the label to apply
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get all labels to find the label ID
        existing_labels = get_existing_labels(service)
        
        if label_name not in existing_labels:
            print(f'Label "{label_name}" does not exist. Creating it first...')
            if label_name in LABEL_COLORS:
                color_config = LABEL_COLORS[label_name]
                created_label = create_label(
                    service, 
                    label_name, 
                    color_config['backgroundColor'], 
                    color_config['textColor']
                )
                if not created_label:
                    return False
                label_id = created_label['id']
            else:
                print(f'Label "{label_name}" not found in config')
                return False
        else:
            label_id = existing_labels[label_name]['id']
        
        # Apply the label to the email
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'addLabelIds': [label_id]}
        ).execute()
        
        print(f'Applied label "{label_name}" to email {email_id}')
        return True
    
    except Exception as error:
        print(f'An error occurred while applying label: {error}')
        return False


def remove_label_from_email(service, email_id, label_name):
    """
    Remove a specific label from an email.
    
    Args:
        service: Authenticated Gmail service object
        email_id: ID of the email to remove label from
        label_name: Name of the label to remove
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get all labels to find the label ID
        existing_labels = get_existing_labels(service)
        
        if label_name not in existing_labels:
            print(f'Label "{label_name}" does not exist')
            return False
        
        label_id = existing_labels[label_name]['id']
        
        # Remove the label from the email
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'removeLabelIds': [label_id]}
        ).execute()
        
        print(f'Removed label "{label_name}" from email {email_id}')
        return True
    
    except Exception as error:
        print(f'An error occurred while removing label: {error}')
        return False


def get_label_suggestions():
    """
    Get all available label names from the config.
    
    Returns:
        List of label names
    """
    return list(LABEL_COLORS.keys())


if __name__ == "__main__":
    # Example usage - this will run if the file is executed directly
    from gmail.auth import authenticate_gmail
    
    print("Authenticating with Gmail...")
    service = authenticate_gmail()
    
    print("Creating all labels from config...")
    results = create_all_labels(service, force_update_colors=False)
    
    print(f"\nResults:")
    print(f"Created: {len(results['created'])} labels")
    print(f"Updated: {len(results['updated'])} labels")
    print(f"Skipped: {len(results['skipped'])} labels")
    print(f"Failed: {len(results['failed'])} labels")
    
    if results['failed']:
        print(f"Failed labels: {results['failed']}")