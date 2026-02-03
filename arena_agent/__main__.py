import argparse
import time
import logging
import yaml
import uvicorn
import os
from .arena import ProductionArenaAgent
from .api import routes

def main():
    parser = argparse.ArgumentParser(description="Arena Agent Production Runner")
    parser.add_argument("--config", help="Path to production configuration file")
    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger("ArenaMain")

    # Load configuration
    config = {}
    if args.config and os.path.exists(args.config):
        try:
            with open(args.config, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Loaded configuration from {args.config}")
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
    else:
        logger.warning("No config file provided or found, using defaults")

    # Environment variables take precedence over config file for sensitive data
    if 'PRIVATE_KEY' in os.environ:
        if 'blockchain' not in config: config['blockchain'] = {}
        config['blockchain']['private_key'] = os.getenv('PRIVATE_KEY')

    if 'CONTRACT_ADDRESS' in os.environ:
        if 'blockchain' not in config: config['blockchain'] = {}
        config['blockchain']['contract_address'] = os.getenv('CONTRACT_ADDRESS')

    # Initialize the Arena Agent with full config
    agent = ProductionArenaAgent(config_dict=config)

    # Wire the agent to the API routes
    routes.arena_agent = agent

    # Start the agent
    logger.info("Starting Arena Agent services...")
    agent.start()

    # Start the API server
    server_config = config.get('server', {})
    host = server_config.get('host', '0.0.0.0')
    port = int(server_config.get('port', 8000))

    logger.info(f"Starting API server on {host}:{port}...")
    uvicorn.run(routes.app, host=host, port=port, log_level="info")

if __name__ == "__main__":
    main()
