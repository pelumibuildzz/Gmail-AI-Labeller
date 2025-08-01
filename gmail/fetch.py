def fetch_latest_emails(service, max_results=50):
    """
    Fetch latest emails and return them in the format:
    {id, subject, sender, snippet, isLabelled}
    
    Args:
        service: Authenticated Gmail service object
        max_results: Maximum number of emails to fetch (default: 10)
    
    Returns:
        List of email dictionaries with the specified format
    """
    try:
        # Get list of message IDs
        results = service.users().messages().list(
            userId='me',
            maxResults=max_results,
            q='in:inbox'  # Only fetch emails from inbox
        ).execute()
        
        messages = results.get('messages', [])
        emails = []
        
        for message in messages:
            # Get full message details
            msg = service.users().messages().get(
                userId='me',
                id=message['id'],
                format='full'
            ).execute()
            
            # Extract headers
            headers = msg['payload'].get('headers', [])
            subject = ''
            sender = ''
            
            for header in headers:
                if header['name'] == 'Subject':
                    subject = header['value']
                elif header['name'] == 'From':
                    sender = header['value']
            
            # Check if email has labels (other than default system labels)
            labels = msg.get('labelIds', [])
            system_labels = ['INBOX', 'UNREAD', 'IMPORTANT', 'STARRED', 'SENT', 'DRAFT', 'SPAM', 'TRASH', 'CATEGORY_PERSONAL', 'CATEGORY_SOCIAL', 'CATEGORY_PROMOTIONS', 'CATEGORY_UPDATES', 'CATEGORY_FORUMS']
            custom_labels = [label for label in labels if label not in system_labels]
            is_labelled = len(custom_labels) > 0
            
            # Create email dictionary
            email_data = {
                'id': message['id'],
                'subject': subject,
                'sender': sender,
                'snippet': msg.get('snippet', ''),
                'isLabelled': is_labelled
            }
            
            emails.append(email_data)
        
        return emails
        
    except Exception as error:
        print(f'An error occurred: {error}')
        return []
    