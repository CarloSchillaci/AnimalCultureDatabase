import logging
import argparse
from acdb.backend.app import app

if __name__ == '__main__':
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Run the ACDB server')
    parser.add_argument('--port', type=int, default=8080, help='Port to run the server on')
    args = parser.parse_args()

    # Set up logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    # Enable Flask debug mode
    app.debug = True
    # Run the app
    app.run(host='0.0.0.0', port=args.port, use_reloader=True) 