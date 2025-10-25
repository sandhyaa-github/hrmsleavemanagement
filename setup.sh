#!/bin/bash


# # Create project structure
# echo "📁 Creating project structure..."

# # Create main project
# django-admin startproject hrms_leave_management
# cd hrms_leave_management

# # Create apps
# python manage.py startapp organizations
# python manage.py startapp employees
# python manage.py startapp policies
# python manage.py startapp leaves
# mkdir -p common
# touch common/__init__.py

# # Create management command directory
# mkdir -p leaves/management/commands2
# touch leaves/management/__init__.py
# touch leaves/management/commands/__init__.py

# Create requirements.txt
echo "📦 Creating requirements.txt..."
cat > requirements.txt << EOF
Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.0
psycopg2-binary==2.9.9
kafka-python==2.0.2
python-decouple==3.8
drf-yasg==1.21.7
Pillow==10.1.0
EOF
# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Start Docker services
echo "🐳 Starting Docker services (PostgreSQL & Kafka)..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo "👤 Create superuser (follow prompts)..."
python manage.py createsuperuser

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Copy model files from artifacts to respective app folders"
echo "2. Run: python manage.py runserver"
echo "3. In another terminal: python manage.py consume_events"
echo "4. Access API docs at: http://localhost:8000/swagger/"
echo ""
echo "🎉 Happy coding!"