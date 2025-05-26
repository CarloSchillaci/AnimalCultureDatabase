import logging
from acdb.backend.app import app

if __name__ == '__main__':
    # Set up logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    # Enable Flask debug mode
    app.debug = True
    # Run the app
    app.run(host='0.0.0.0', port=5000, use_reloader=True) 