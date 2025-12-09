# Conference Ticket Generator

A web application that generates conference tickets and automatically sends them via email.

## Features
- Generate personalized conference tickets
- Automatic email delivery with ticket details
- GitHub avatar integration
- Responsive design

## Deployment on Render

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin YOUR_GITHUB_REPO_URL
git push -u origin main
```

### Step 2: Deploy on Render
1. Go to [render.com](https://render.com) and sign up
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: conference-ticket-generator
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

### Step 3: Set Environment Variables
In Render dashboard, add these environment variables:
- `EMAIL_ADDRESS` = `ocooper830@gmail.com`
- `EMAIL_PASSWORD` = `vgyqpnzyidhqclvo`

### Step 4: Deploy
Click "Create Web Service" and wait for deployment to complete.

## Email Automation
The app automatically sends emails to users when they generate tickets. Emails include:
- Ticket number
- User's full name
- GitHub username
- Event date and location

## Local Development
```bash
pip install -r requirements.txt
python app.py
```

Visit `http://localhost:5000`
