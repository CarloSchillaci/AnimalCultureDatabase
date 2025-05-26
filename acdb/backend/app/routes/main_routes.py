from flask import Blueprint, render_template, current_app, redirect

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return '''
    <html>
        <head>
            <title>Animal Culture Database - Start Menu</title>
            <style>
                body { font-family: Arial, sans-serif; background: #f8f9fa; margin: 0; padding: 0; }
                .container { max-width: 500px; margin: 80px auto; background: #fff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); padding: 32px; }
                h1 { text-align: center; color: #333; }
                ul { list-style: none; padding: 0; }
                li { margin: 18px 0; }
                a { display: block; padding: 12px 0; background: #007bff; color: #fff; text-align: center; border-radius: 4px; text-decoration: none; font-size: 1.1em; transition: background 0.2s; }
                a:hover { background: #0056b3; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Animal Culture Database</h1>
                <ul>
                    <li><a href="/docs">API Documentation</a></li>
                    <li><a href="/api/behaviors/">View All Behaviors</a></li>
                    <li><a href="/api/species/">View All Species</a></li>
                    <li><a href="/api/groups/">View All Groups</a></li>
                </ul>
            </div>
        </body>
    </html>
    '''

@bp.route('/test')
def test():
    return 'Hello, world!', 200 