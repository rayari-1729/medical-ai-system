from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print(f"Starting Medical AI System on {host}:{port}")
    print(f"Debug mode: {debug}")
    print("Available endpoints:")
    print("- GET  /api/auth/health")
    print("- POST /api/auth/register")
    print("- POST /api/auth/login")
    print("- POST /api/consultation/start")
    print("- GET  /api/consultation/history")
    
    app.run(debug=debug, host=host, port=port)
