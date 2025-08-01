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


def parse_label_hierarchy(label_name):
    """
    Parse a label name to extract parent and child components.
    
    Args:
        label_name: Label name like "School/Assignments" or "Dev/APIs & Keys"
    
    Returns:
        Tuple of (parent_name, child_name) or (None, label_name) if no hierarchy
    """
    if '/' in label_name:
        parts = label_name.split('/', 1)  # Split only on first slash
        return parts[0].strip(), parts[1].strip()
    return None, label_name


def create_parent_label(service, parent_name):
    """
    Create a parent label (category) without colors.
    
    Args:
        service: Authenticated Gmail service object
        parent_name: Name of the parent label to create
    
    Returns:
        Created parent label object or None if failed
    """
    try:
        label_object = {
            'name': parent_name,
            'messageListVisibility': 'show',
            'labelListVisibility': 'labelShow'
        }
        
        created_label = service.users().labels().create(
            userId='me',
            body=label_object
        ).execute()
        
        print(f'Created parent label: {parent_name}')
        return created_label
    
    except Exception as error:
        print(f'An error occurred while creating parent label "{parent_name}": {error}')
        return None


def create_child_label(service, parent_id, child_name, background_color, text_color):
    """
    Create a child label under a parent with specified colors.
    
    Args:
        service: Authenticated Gmail service object
        parent_id: ID of the parent label
        child_name: Name of the child label
        background_color: Hex color code for background
        text_color: Hex color code for text
    
    Returns:
        Created child label object or None if failed
    """
    try:
        label_object = {
            'name': child_name,
            'messageListVisibility': 'show',
            'labelListVisibility': 'labelShow',
            'color': {
                'backgroundColor': background_color,
                'textColor': text_color
            }
        }
        
        # Add parent reference for nested structure
        if parent_id:
            label_object['type'] = 'user'
            # Note: Gmail API doesn't have explicit parent-child in creation,
            # but the nesting is achieved through naming convention
            full_name = f"{child_name}"
            label_object['name'] = full_name
        
        created_label = service.users().labels().create(
            userId='me',
            body=label_object
        ).execute()
        
        print(f'Created child label: {child_name} under parent')
        return created_label
    
    except Exception as error:
        print(f'An error occurred while creating child label "{child_name}": {error}')
        return None


def create_label(service, label_name, background_color, text_color, parent_id=None):
    """
    Create a single label in Gmail with specified colors.
    Handles both parent and child labels.
    
    Args:
        service: Authenticated Gmail service object
        label_name: Name of the label to create
        background_color: Hex color code for background (e.g., "#FF0000")
        text_color: Hex color code for text (e.g., "#FFFFFF")
        parent_id: ID of parent label if this is a child label
    
    Returns:
        Created label object or None if failed
    """
    try:
        label_object = {
            'name': label_name,
            'messageListVisibility': 'show',
            'labelListVisibility': 'labelShow'
        }
        
        # Only add colors if provided (parent labels might not have colors)
        if background_color and text_color:
            label_object['color'] = {
                'backgroundColor': background_color,
                'textColor': text_color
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
    Create all labels defined in config/labels.py with proper nesting.
    Creates parent labels first, then child labels.
    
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
        'failed': [],
        'parents_created': []
    }
    
    # First pass: identify and create parent labels
    parent_labels = {}
    child_labels = {}
    
    for label_name, color_config in LABEL_COLORS.items():
        parent_name, child_name = parse_label_hierarchy(label_name)
        
        if parent_name:
            # This is a nested label
            if parent_name not in parent_labels:
                parent_labels[parent_name] = []
            child_labels[label_name] = {
                'parent': parent_name,
                'child': child_name,
                'config': color_config
            }
        else:
            # This is a top-level label
            child_labels[label_name] = {
                'parent': None,
                'child': child_name,
                'config': color_config
            }
    
    # Create parent labels first
    created_parents = {}
    for parent_name in parent_labels.keys():
        if parent_name not in existing_labels:
            parent_label = create_parent_label(service, parent_name)
            if parent_label:
                created_parents[parent_name] = parent_label
                results['parents_created'].append(parent_name)
                # Refresh existing labels to include the new parent
                existing_labels[parent_name] = parent_label
            else:
                results['failed'].append(parent_name)
        else:
            created_parents[parent_name] = existing_labels[parent_name]
    
    # Create child labels
    for full_label_name, label_info in child_labels.items():
        parent_name = label_info['parent']
        child_name = label_info['child']
        color_config = label_info['config']
        background_color = color_config['backgroundColor']
        text_color = color_config['textColor']
        
        # For nested labels, we need to create them with the full path name
        if parent_name:
            # Gmail expects nested labels to be named like "Parent/Child"
            actual_label_name = f"{parent_name}/{child_name}"
        else:
            actual_label_name = child_name
        
        if actual_label_name in existing_labels:
            if force_update_colors:
                # Update existing label colors
                label_id = existing_labels[actual_label_name]['id']
                updated_label = update_label_colors(
                    service, label_id, background_color, text_color
                )
                if updated_label:
                    results['updated'].append(actual_label_name)
                    print(f'Updated colors for label: {actual_label_name}')
                else:
                    results['failed'].append(actual_label_name)
            else:
                results['skipped'].append(actual_label_name)
                print(f'Label already exists: {actual_label_name}')
        else:
            # Create new nested label
            parent_id = created_parents.get(parent_name, {}).get('id') if parent_name else None
            created_label = create_label(
                service, actual_label_name, background_color, text_color, parent_id
            )
            if created_label:
                results['created'].append(actual_label_name)
            else:
                results['failed'].append(actual_label_name)
    
    return results


def apply_label_to_email(service, email_id, label_name):
    """
    Apply a specific label to an email.
    Handles both flat and nested label names.
    
    Args:
        service: Authenticated Gmail service object
        email_id: ID of the email to label
        label_name: Name of the label to apply (e.g., "School/Assignments")
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get all labels to find the label ID
        existing_labels = get_existing_labels(service)
        
        # For nested labels, we need to check the full path name
        parent_name, child_name = parse_label_hierarchy(label_name)
        if parent_name:
            actual_label_name = f"{parent_name}/{child_name}"
        else:
            actual_label_name = label_name
        
        if actual_label_name not in existing_labels:
            print(f'Label "{actual_label_name}" does not exist. Creating it first...')
            if label_name in LABEL_COLORS:
                color_config = LABEL_COLORS[label_name]
                
                # Create parent label if needed
                if parent_name and parent_name not in existing_labels:
                    parent_label = create_parent_label(service, parent_name)
                    if parent_label:
                        existing_labels[parent_name] = parent_label
                
                # Create the main label
                created_label = create_label(
                    service, 
                    actual_label_name, 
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
            label_id = existing_labels[actual_label_name]['id']
        
        # Apply the label to the email
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'addLabelIds': [label_id]}
        ).execute()
        
        print(f'Applied label "{actual_label_name}" to email {email_id}')
        return True
    
    except Exception as error:
        print(f'An error occurred while applying label: {error}')
        return False


def remove_label_from_email(service, email_id, label_name):
    """
    Remove a specific label from an email.
    Handles both flat and nested label names.
    
    Args:
        service: Authenticated Gmail service object
        email_id: ID of the email to remove label from
        label_name: Name of the label to remove (e.g., "School/Assignments")
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get all labels to find the label ID
        existing_labels = get_existing_labels(service)
        
        # For nested labels, we need to check the full path name
        parent_name, child_name = parse_label_hierarchy(label_name)
        if parent_name:
            actual_label_name = f"{parent_name}/{child_name}"
        else:
            actual_label_name = label_name
        
        if actual_label_name not in existing_labels:
            print(f'Label "{actual_label_name}" does not exist')
            return False
        
        label_id = existing_labels[actual_label_name]['id']
        
        # Remove the label from the email
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'removeLabelIds': [label_id]}
        ).execute()
        
        print(f'Removed label "{actual_label_name}" from email {email_id}')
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
    
    print("Creating all labels from config with nested structure...")
    results = create_all_labels(service, force_update_colors=False)
    
    print(f"\nResults:")
    print(f"Parent labels created: {len(results['parents_created'])} - {results['parents_created']}")
    print(f"Child labels created: {len(results['created'])} labels")
    print(f"Updated: {len(results['updated'])} labels")
    print(f"Skipped: {len(results['skipped'])} labels")
    print(f"Failed: {len(results['failed'])} labels")
    
    if results['failed']:
        print(f"Failed labels: {results['failed']}")
    
    print(f"\nLabel hierarchy created:")
    for label_name in LABEL_COLORS.keys():
        parent_name, child_name = parse_label_hierarchy(label_name)
        if parent_name:
            print(f"  {parent_name}/")
            print(f"    └── {child_name}")
        else:
            print(f"  {child_name}")