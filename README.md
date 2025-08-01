# 🤖 Gmail AI Labeler

**Automatically classify and organize your Gmail inbox using AI-powered email labeling**

---

## 👨‍💻 **Author**
**Created by:** [Oluwapelumi Fadahunsi](https://github.com/oluwapelumi-fadahunsi)  
*AI-powered email organization made simple*

---

## 📋 **Overview**

Gmail AI Labeler is an intelligent email management system that automatically classifies and labels your Gmail emails using the power of Llama 3 AI model. Say goodbye to manual email sorting and let AI organize your inbox efficiently!

### ✨ **Key Features**

- 🤖 **AI-Powered Classification** - Uses Llama 3 model via Ollama for intelligent email categorization
- 🏷️ **Automatic Label Creation** - Creates and manages Gmail labels with custom colors and hierarchies
- 📧 **Smart Email Processing** - Fetches and processes emails intelligently, skipping already labeled ones
- 🎯 **Flexible Operation** - Process latest emails or target specific ones by ID
- 📊 **Detailed Analytics** - Provides confidence scores and reasoning for each classification
- 🌈 **Color-Coded Labels** - Beautifully organized labels with semantic color schemes
- ⚡ **Batch Processing** - Efficiently handles multiple emails at once

---

## 🛠️ **Installation**

### **Prerequisites**
- Python 3.7+
- [Ollama](https://ollama.ai/) installed with Llama 3 model
- Gmail API credentials

### **Setup Steps**

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd gmail_ai_labeler
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Gmail API credentials:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable Gmail API
   - Create credentials (OAuth 2.0 Client IDs)
   - Download the credentials file as `credentials/credentials.json`

4. **Install and set up Ollama:**
   ```bash
   # Install Ollama (visit https://ollama.ai for instructions)
   ollama pull llama3
   ```

---

## 🚀 **Usage**

### **Basic Usage**
```bash
# Process latest 20 emails
python main.py

# Process specific emails by ID
python main.py 18c2a1b2c3d4e5f6 18c2a1b2c3d4e5f7

# Show help
python main.py --help
```

### **What It Does**
1. 🔐 Authenticates with your Gmail account
2. 🏷️ Sets up predefined labels in your Gmail
3. 📬 Fetches emails from your inbox
4. 🤖 Classifies emails using AI
5. 🎯 Applies appropriate labels automatically
6. 📊 Provides detailed progress and results

---

## 📂 **Project Structure**

```
gmail_ai_labeler/
├── main.py                 # Main execution script
├── requirements.txt        # Python dependencies
├── token.json              # OAuth tokens (auto-generated)
├── README.md              # This file
├── ai/
│   └── classifier.py      # AI classification logic
├── config/
│   └── labels.py          # Label definitions and colors
├── credentials/
│   └── credentials.json   # Gmail API credentials
└── gmail/
    ├── auth.py            # Gmail authentication
    ├── fetch.py           # Email fetching logic
    └── label.py           # Label management
```

---

## 🏷️ **Label Categories**

The system uses intelligently designed label categories with semantic color coding:

### **📚 Academic (Blue Shades)**
- School/Assignments
- School/Results  
- School/Announcements

### **💻 Development & Tech (Green Shades)**
- Dev/Repositories
- Dev/APIs & Keys
- Dev/Tools
- Dev/Newsletters
- Dev/Courses
- Dev/Communities

### **💰 Finance (Yellow Shades)**
- Finance/Receipts
- Finance/Subscriptions
- Finance/Bank Alerts

### **🧠 Productivity (Purple Shades)**
- Productivity/Calendar & Events
- Productivity/To-Read
- Productivity/To-Do
- Productivity/Notes

### **📩 Accounts (Blue Shades)**
- Accounts/New Signups
- Accounts/Verification Emails
- Accounts/Password Resets

### **🔥 Opportunities (Orange Shades)**
- Opportunities/Jobs & Internships
- Opportunities/Freelance & Gigs
- Opportunities/Scholarships
- Opportunities/Hackathons & Competitions
- Opportunities/Grants & Fellowships

### **📢 Promotions (Pink Shades)**
- Promos/SaaS
- Promos/Events & Webinars
- Promos/Student Discounts

### **🤖 AI & Startups (Teal Shades)**
- AI & Startups/AI Tools & APIs
- AI & Startups/Startup Newsletters
- AI & Startups/Beta Access

### **📱 Social (Purple Shades)**
- Social/Clubs & Campus Events
- Social/Social Media
- Social/Newsletters & Self-Dev

### **🗑️ Low Priority (Gray Shades)**
- Clutter/Spammy Tools
- Clutter/Ignore & Unsubscribe Later
- Clutter/Noisy Marketing

---

## 🔧 **Configuration**

### **Customizing Labels**
Edit `config/labels.py` to add, remove, or modify label categories:

```python
LABEL_COLORS = {
    "Your Category/Subcategory": {
        "backgroundColor": "#color_hex", 
        "textColor": "#color_hex"
    },
    # Add more labels...
}
```

### **Adjusting Email Fetch Count**
Modify the `max_emails` variable in `main.py`:

```python
max_emails = 50  # Fetch up to 50 emails
```

---

## 🔒 **Security & Privacy**

- 🔐 Uses OAuth 2.0 for secure Gmail access
- 🏠 All processing happens locally on your machine
- 🚫 No email content is sent to external services (except local Ollama)
- 🗂️ Credentials are stored securely using Google's official libraries

---

## 🤝 **Contributing**

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### **Development Setup**
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 **Acknowledgments**

- **Ollama Team** - For providing easy local AI model access
- **Google** - For the Gmail API
- **Meta** - For the Llama 3 model
- **Python Community** - For the amazing libraries

---

## 📞 **Support**

If you encounter any issues or have questions:

1. 📖 Check the [Issues](../../issues) page
2. 💬 Start a [Discussion](../../discussions)
3. 📧 Contact the author: [Oluwapelumi Fadahunsi](mailto:your-email@example.com)

---

## 🌟 **Show Your Support**

If this project helped you organize your inbox, please consider:
- ⭐ Starring the repository
- 🍴 Forking for your own use
- 📢 Sharing with others who might benefit

---

**Made with ❤️ by [Oluwapelumi Fadahunsi](https://github.com/oluwapelumi-fadahunsi)**

*Bringing AI-powered organization to your digital life, one email at a time.*
