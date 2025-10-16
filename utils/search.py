from pystac_client import Client
import planetary_computer as pc
import logging


def search_first(config):
    
    y,x = config.get("center")
    w = config.get("Width")
    h = config.get("Height")
    bbox = [x - w/2, y - h/2, x + w/2, y + h/2]

    catalog = Client.open(config.get("catelogURL"))

    # Search for Landsat-8 Collection 2 Level 2 scenes
    search = catalog.search(
        collections=[config.get("Collection")],
        bbox=bbox,
        datetime=f"{config.get('DateRange').get('Start')}/{config.get('DateRange').get('End')}",  # Recent year
        query={"eo:cloud_cover": {"lt": config.get("CloudCover")}},  # Low cloud cover
        max_items=config.get("MaxResults")
    )

    items = list(search.items())
    logging.info(f"Found {len(items)} items")

    if not items:
        raise ValueError(f"No suitable Landsat-8 scenes found for bbox {bbox}")    
    
    best_item = items[-1] # Default to the first item

    return best_item