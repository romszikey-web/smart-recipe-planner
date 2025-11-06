# 🍽️ Smart Recipe Planner

A Django-based web application that helps users discover recipes, manage their pantry inventory, create shopping lists, and plan meals efficiently.

## ✨ Features

- **Recipe Discovery**: Browse and search recipes from TheMealDB API
- **Custom Recipes**: Create and save your own recipes with images
- **Pantry Management**: Track ingredients you have at home
- **Shopping List**: Automatically generate shopping lists based on recipes
- **User Authentication**: Secure user accounts with personalized data
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🛠️ Technologies Used

- **Backend**: Django 5.2.6
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Media Storage**: Cloudinary
- **Static Files**: WhiteNoise
- **External API**: TheMealDB API
- **Deployment**: Render

## 📋 Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git
- Cloudinary account (for media storage)

## 🚀 Local Development Setup

### 1. Clone the repository

```bash
git clone https://github.com/romszikey-web/smart-recipe-planner.git
cd smartplanner
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

**Generate a SECRET_KEY:**

```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` in your browser.

## 📁 Project Structure

```
smartplanner/
├── apps/
│   ├── users/          # User authentication and profiles
│   ├── recipes/        # Recipe management and API integration
│   └── pantry/         # Pantry and shopping list management
├── smartplanner/       # Project settings and configuration
├── static/             # Static files (CSS, JS, images)
├── templates/          # HTML templates
├── media/              # User uploads (development only)
├── .env                # Environment variables (not in git)
├── .gitignore
├── build.sh            # Render build script
├── manage.py
├── requirements.txt
└── README.md
```

## 🌐 Deployment to Render

### Prerequisites

1. GitHub account with your code pushed
2. Render account (sign up at https://render.com)
3. Cloudinary account for media storage

### Step 1: Create PostgreSQL Database on Render

1. Log in to Render Dashboard
2. Click **"New +"** → **"PostgreSQL"**
3. Configure:
   - **Name**: `smartplanner-db` (or your choice)
   - **Database**: `smartplanner`
   - **User**: `smartplanner_user`
   - **Region**: Choose closest to you
   - **Plan**: Free
4. Click **"Create Database"**
5. **Copy the Internal Database URL** (you'll need this)

### Step 2: Create Web Service on Render

1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Configure:

   **Basic Settings:**

   - **Name**: `smartplanner` (or your choice)
   - **Region**: Same as your database
   - **Branch**: `main`
   - **Root Directory**: Leave blank
   - **Runtime**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn smartplanner.wsgi:application`

   **Environment Variables** (click "Add Environment Variable"):

```
   SECRET_KEY=<generate-a-new-secret-key>
   DEBUG=False
   ALLOWED_HOSTS=<your-render-url>.onrender.com
   DATABASE_URL=<paste-your-internal-database-url>
   CLOUDINARY_CLOUD_NAME=<your-cloudinary-cloud-name>
   CLOUDINARY_API_KEY=<your-cloudinary-api-key>
   CLOUDINARY_API_SECRET=<your-cloudinary-api-secret>
   PYTHON_VERSION=3.11.0
```

4. Click **"Create Web Service"**

### Step 3: Monitor Deployment

- Watch the deployment logs in real-time
- First deployment takes 5-10 minutes
- Once complete, your app will be live at: `https://your-app-name.onrender.com`

### Step 4: Create Superuser in Production

After successful deployment:

1. Go to your Render Dashboard
2. Click on your web service
3. Click **"Shell"** tab
4. Run:

```bash
   python manage.py createsuperuser
```

5. Follow prompts to create admin account

## 🔐 Important Security Notes

- ✅ Never commit `.env` file to Git
- ✅ Use strong, unique SECRET_KEY in production
- ✅ Keep DEBUG=False in production
- ✅ Regularly update dependencies for security patches
- ✅ Use environment variables for all sensitive data

## 🐛 Troubleshooting

### Static files not loading

```bash
python manage.py collectstatic --no-input
```

### Database connection errors

- Verify DATABASE_URL is correct
- Check PostgreSQL database is running on Render

### Media uploads not working

- Verify Cloudinary credentials in environment variables
- Check CLOUDINARY_STORAGE configuration in settings.py

### Application crashes on Render

- Check deployment logs in Render dashboard
- Verify all environment variables are set correctly
- Ensure build.sh is executable (`chmod +x build.sh`)

## 📝 Environment Variables Reference

| Variable                | Description                  | Required        | Example                          |
| ----------------------- | ---------------------------- | --------------- | -------------------------------- |
| `SECRET_KEY`            | Django secret key            | Yes             | `django-insecure-abc123...`      |
| `DEBUG`                 | Debug mode (True/False)      | Yes             | `False`                          |
| `ALLOWED_HOSTS`         | Comma-separated hosts        | Yes             | `yourapp.onrender.com`           |
| `DATABASE_URL`          | PostgreSQL connection string | Production only | `postgresql://user:pass@host/db` |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name        | Yes             | `dxyz123`                        |
| `CLOUDINARY_API_KEY`    | Cloudinary API key           | Yes             | `123456789`                      |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret        | Yes             | `abcdef123`                      |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 👤 Author

- GitHub: [Eromosele israel](https://github.com/romszikey-web)

## 🙏 Acknowledgments

- [TheMealDB](https://www.themealdb.com/) for recipe API
- [Django](https://www.djangoproject.com/) framework
- [Render](https://render.com/) for hosting
- [Cloudinary](https://cloudinary.com/) for media storage
