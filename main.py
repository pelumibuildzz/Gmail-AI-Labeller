#!/usr/bin/env python3
"""
Gmail AI Labeler - Automatically classify and label emails using AI

This script fetches emails from Gmail, classifies them using Llama 3 model,
and applies appropriate labels based on the classification results.
"""

import sys
import os
from typing import List, Dict, Any

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gmail.auth import authenticate_gmail
from gmail.fetch import fetch_latest_emails
from gmail.label import apply_label_to_email, create_all_labels
from ai.classifier import classify_multiple_emails


def main():
    """
    Main function to fetch and label emails using AI classification.
    """
    print("🚀 Starting Gmail AI Labeler...")
    
    try:
        # Step 1: Authenticate with Gmail
        print("\n📧 Authenticating with Gmail...")
        service = authenticate_gmail()
        print("✅ Successfully authenticated with Gmail!")
        
        # Step 2: Ensure all labels exist in Gmail
        print("\n🏷️  Setting up labels...")
        label_results = create_all_labels(service, force_update_colors=False)
        
        if label_results['parents_created']:
            print(f"✅ Created {len(label_results['parents_created'])} parent labels")
        if label_results['created']:
            print(f"✅ Created {len(label_results['created'])} new labels")
        if label_results['skipped']:
            print(f"ℹ️  Skipped {len(label_results['skipped'])} existing labels")
        if label_results['failed']:
            print(f"❌ Failed to create {len(label_results['failed'])} labels: {label_results['failed']}")
        
        # Step 3: Fetch latest emails
        print("\n📬 Fetching latest emails...")
        max_emails = 50  # Adjust this number as needed
        emails = fetch_latest_emails(service, max_results=max_emails)
        
        if not emails:
            print("📭 No emails found to process.")
            return
        
        print(f"✅ Found {len(emails)} emails to process")
        
        # Filter out already labeled emails
        unlabeled_emails = [email for email in emails if not email.get('isLabelled', False)]
        
        if not unlabeled_emails:
            print("ℹ️  All emails are already labeled. Nothing to do!")
            return
        
        print(f"📋 Processing {len(unlabeled_emails)} unlabeled emails...")
        
        # Step 4: Classify emails using AI
        print("\n🤖 Classifying emails with AI...")
        classifications = classify_multiple_emails(unlabeled_emails)
        
        if not classifications:
            print("❌ No classifications were generated.")
            return
        
        print(f"✅ Generated {len(classifications)} classifications")
        
        # Step 5: Apply labels to emails
        print("\n🏷️  Applying labels to emails...")
        success_count = 0
        failed_count = 0
        
        for classification in classifications:
            email_id = classification['email_id']
            suggested_label = classification['suggested_label']
            confidence = classification['confidence']
            reasoning = classification['reasoning']
            
            # Find the original email for context
            original_email = next((e for e in unlabeled_emails if e['id'] == email_id), None)
            if original_email:
                subject = original_email.get('subject', 'No Subject')[:50] + '...' if len(original_email.get('subject', '')) > 50 else original_email.get('subject', 'No Subject')
                sender = original_email.get('sender', 'Unknown')
                
                print(f"\n📧 Email: \"{subject}\" from {sender}")
                print(f"🎯 Suggested label: {suggested_label}")
                print(f"📊 Confidence: {confidence:.2f}")
                print(f"💭 Reasoning: {reasoning}")
                
                # Apply the label
                if apply_label_to_email(service, email_id, suggested_label):
                    print("✅ Label applied successfully!")
                    success_count += 1
                else:
                    print("❌ Failed to apply label")
                    failed_count += 1
            else:
                print(f"❌ Could not find original email for ID: {email_id}")
                failed_count += 1
        
        # Step 6: Summary
        print("\n" + "="*60)
        print("📊 SUMMARY")
        print("="*60)
        print(f"📧 Total emails fetched: {len(emails)}")
        print(f"🔍 Emails processed: {len(unlabeled_emails)}")
        print(f"✅ Successfully labeled: {success_count}")
        print(f"❌ Failed to label: {failed_count}")
        
        if success_count > 0:
            print(f"\n🎉 Successfully processed {success_count} emails!")
        
        if failed_count > 0:
            print(f"\n⚠️  {failed_count} emails could not be labeled. Check the logs above for details.")
        
    except KeyboardInterrupt:
        print("\n⏹️  Process interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def process_specific_emails(email_ids: List[str]):
    """
    Process specific emails by their IDs.
    
    Args:
        email_ids: List of Gmail message IDs to process
    """
    print(f"🎯 Processing specific emails: {email_ids}")
    
    try:
        # Authenticate with Gmail
        service = authenticate_gmail()
        
        # Ensure labels exist
        create_all_labels(service, force_update_colors=False)
        
        # Fetch specific emails
        emails = []
        for email_id in email_ids:
            try:
                msg = service.users().messages().get(
                    userId='me',
                    id=email_id,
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
                
                # Check if already labeled
                labels = msg.get('labelIds', [])
                system_labels = ['INBOX', 'UNREAD', 'IMPORTANT', 'STARRED', 'SENT', 'DRAFT', 'SPAM', 'TRASH']
                custom_labels = [label for label in labels if label not in system_labels]
                is_labelled = len(custom_labels) > 0
                
                email_data = {
                    'id': email_id,
                    'subject': subject,
                    'sender': sender,
                    'snippet': msg.get('snippet', ''),
                    'isLabelled': is_labelled
                }
                
                emails.append(email_data)
                
            except Exception as e:
                print(f"❌ Failed to fetch email {email_id}: {str(e)}")
        
        if not emails:
            print("❌ No valid emails found to process.")
            return
        
        # Classify and label emails
        classifications = classify_multiple_emails(emails)
        
        for classification in classifications:
            email_id = classification['email_id']
            suggested_label = classification['suggested_label']
            
            if apply_label_to_email(service, email_id, suggested_label):
                print(f"✅ Applied label '{suggested_label}' to email {email_id}")
            else:
                print(f"❌ Failed to apply label to email {email_id}")
                
    except Exception as e:
        print(f"❌ Error processing specific emails: {str(e)}")


if __name__ == "__main__":
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help" or sys.argv[1] == "-h":
            print("Gmail AI Labeler")
            print("================")
            print("Usage:")
            print("  python main.py                    # Process latest emails")
            print("  python main.py <email_id1> <email_id2> ...  # Process specific emails")
            print("  python main.py --help             # Show this help message")
            sys.exit(0)
        else:
            # Process specific email IDs provided as arguments
            email_ids = sys.argv[1:]
            process_specific_emails(email_ids)
    else:
        # Run the main process
        main()