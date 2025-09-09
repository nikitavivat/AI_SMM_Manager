# SMM Manager

Professional social media management system with automated content generation and scheduling capabilities.

## 🚀 Key Features

- **🤖 AI Content Generation** - GPT-powered content creation
- **📱 Telegram Bot Interface** - User-friendly interaction
- **🌐 Multi-platform Support** - Telegram, Instagram, VK integration
- **💳 Payment Integration** - YooKassa payment processing
- **📚 Knowledge Base System** - Personalized content management
- **⚙️ Admin Panel** - Comprehensive system management
- **📊 Analytics & Reporting** - Performance tracking

## 🏗️ Architecture

### Microservices Structure

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Telegram Bot  │    │   AI Service    │    │ Payment Service │
│   (Interface)   │    │  (GPT Integration) │    │  (YooKassa)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Social Media    │    │   Admin Panel   │    │   Scheduler     │
│   Service       │    │   (Management)  │    │  (Automation)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📦 Installation

### 1. Clone Repository
```bash
git clone https://github.com/your-username/smm-manager.git
cd smm-manager
```

### 2. Create Virtual Environment
```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp .env.example .env
# Edit .env file with your credentials
```

### 5. Database Setup
```bash
python scripts/setup_database.py
```

### 6. Run Application
```bash
python main.py
```

## ⚙️ Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/smm_db

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token

# OpenAI GPT
OPENAI_API_KEY=your_openai_key

# YooKassa
YOOKASSA_SHOP_ID=your_shop_id
YOOKASSA_SECRET_KEY=your_secret_key

# Admin Panel
ADMIN_SECRET_KEY=your_secret_key
```

### Service Setup

#### Telegram Bot
1. Create bot via @BotFather
2. Get bot token
3. Configure webhook

#### Social Networks
1. **Instagram**: Create app in Facebook Developer
2. **VK**: Create app in VK Developer
3. Get access tokens

#### YooKassa
1. Register at YooKassa
2. Get Shop ID and Secret Key
3. Configure webhook for notifications

## 🚀 Running

### Main Services
```bash
# Start bot
python run_bot.py

# Start admin panel
python run_admin.py

# Start scheduler
python -m services.scheduler.post_scheduler
```

### Systemd Services (Linux)
```bash
# Install services
sudo cp systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload

# Start services
sudo systemctl enable smm-bot smm-admin smm-scheduler
sudo systemctl start smm-bot smm-admin smm-scheduler
```

## 📁 Project Structure

```
smm-manager/
├── core/                   # Core application logic
│   ├── config/            # Configuration files
│   ├── database/          # Database management
│   └── messages.py        # Bot messages
├── services/              # Microservices
│   ├── admin/             # Admin panel
│   ├── ai_service/        # AI content generation
│   ├── content_planning/  # Content planning
│   ├── payment_service/   # Payment processing
│   ├── scheduler/         # Task scheduling
│   ├── social_media/      # Social media integration
│   └── telegram_bot/      # Telegram bot
│       ├── bot.py         # Main bot class
│       ├── states.py      # FSM states
│       ├── keyboards.py   # Bot keyboards
│       ├── utils.py       # Utilities
│       ├── filters.py     # Message filters
│       └── handlers/      # Message handlers
├── docs/                  # Documentation
├── scripts/               # Utility scripts
├── storage/               # File storage
├── systemd/               # Systemd services
└── logs/                  # Application logs
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific tests
pytest tests/unit/test_models.py::TestUser
```

## 📚 Documentation

- [Project Architecture](docs/README.md)
- [Project Structure](docs/project_structure.md)
- [Deployment Guide](docs/deployment_guide.md)
- [Testing Guide](docs/testing_guide.md)
- [Monitoring Guide](docs/monitoring_guide.md)
- [Admin Panel Guide](docs/admin_panel_guide.md)
- [Telegram Bot Guide](docs/telegram_bot_guide.md)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under MIT License - see [LICENSE](LICENSE) file for details.

## 🆘 Support

If you have questions or issues:

1. Check [documentation](docs/)
2. Create [Issue](https://github.com/your-username/smm-manager/issues)
3. Contact developers

## ✨ Features

- **🔧 Scalability**: Microservices architecture
- **🔒 Security**: All tokens in environment variables
- **📊 Monitoring**: Built-in logging and metrics
- **🌐 Flexibility**: Multi-platform social media support
- **⚡ Performance**: Asynchronous processing
- **🎯 Professional**: Clean, maintainable code structure

## 🎯 Use Cases

- **Restaurants**: Automated social media content for restaurants
- **Small Businesses**: Social media management automation
- **Content Creators**: AI-powered content generation
- **Marketing Agencies**: Client social media management

## 🛠️ Tech Stack

- **Backend**: Python 3.11+
- **Database**: PostgreSQL
- **Bot Framework**: aiogram
- **AI**: OpenAI GPT
- **Payments**: YooKassa
- **Scheduling**: APScheduler
- **Admin**: Flask
- **Deployment**: Systemd

---

**Ready to automate your social media management?** 🚀

Clone, configure, and start managing your social media presence with AI-powered automation!