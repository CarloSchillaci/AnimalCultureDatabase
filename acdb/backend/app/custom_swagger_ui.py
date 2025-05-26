from flask import url_for
from flask_restx import apidoc
import re

def custom_ui_for_api(api_instance):
    """Generates the Swagger UI HTML string and injects a 'Back to Home' link."""
    # apidoc.ui_for(api_instance) returns the HTML string directly.
    html_content = apidoc.ui_for(api_instance)

    # Prepare the 'Back to Home' link
    # Assuming the root menu is at '/' and its endpoint is 'main.index'
    home_url = url_for('main.index', _external=False)
    back_button_html = f'''
    <div style="position: fixed; top: 10px; left: 10px; z-index: 10000; background-color: #007bff; color: white; padding: 10px 15px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.2); font-family: Arial, sans-serif;">
        <a href="{home_url}" style="color: white; text-decoration: none;">&laquo; Back to Home Menu</a>
    </div>
    '''

    # Inject the button into the HTML.
    # A common place to inject is right after the <body> tag.
    if '<body>' in html_content:
        html_content = html_content.replace('<body>', f'<body>\n{back_button_html}', 1)
    elif '<body ' in html_content: # Handle cases like <body class="...">
        html_content = re.sub(r'(<body[^>]*>)', rf'\1\n{back_button_html}', html_content, 1)
    else:
        # Fallback if <body> tag is not found as expected
        # This might not display correctly
        html_content = back_button_html + html_content
        
    return html_content # Return the modified HTML string directly 