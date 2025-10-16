import os
import logging
import warnings
import yaml


from utils.save_tif import download_tif
from utils.road_network import get_road_network
from utils.map_overlay import create_map_overlay
from utils.landsat_manager import LandsatProcessor

warnings.filterwarnings("ignore")



def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    config = yaml.safe_load(open("config.yaml"))

    processor = LandsatProcessor(config, logger)

    processor.ensure_directories()
    
    scene_info = processor.find_landsat_scene() # Find latest landsat scene

    for band in processor.config.get("Bands"): # Download bands
        if f"{band}_url" not in scene_info:
            raise ValueError(f"Missing URL for band: {band}")
        path = download_tif(processor.config, band, processor.logger, processor.bbox, scene_info[f"{band}_url"])
        scene_info[f"{band}_path"] = path

    # True Color Composite
    red_path = scene_info.get("red_path")
    green_path = scene_info.get("green_path")
    blue_path = scene_info.get("blue_path")
    tcc_path, tcc_georef_path = processor.create_true_color_composite(red_path, green_path, blue_path)

    # road network from OSM
    roads_gdf = get_road_network(processor.logger, processor.bbox)
    output_path = os.path.join(processor.output_dir, "map.jpg")
    map_path = create_map_overlay(tcc_georef_path, roads_gdf, output_path, processor.logger)

    # Clean up temporary files
    # self.cleanup_temp_files()

    results = {
        "tcc_image": tcc_path,
        "map_image": map_path,
        "status": "success"
    }

    processor.logger.info("Processing completed successfully!")
    processor.logger.info(f"True-color image: {tcc_path}")
    processor.logger.info(f"Map with roads: {map_path}")



    # results = processor.process()

    if results["status"] == "success":
        print("Processing completed successfully!")
        print(f"True color composite saved: {results['tcc_image']}")
        print(f"Map saved: {results['map_image']}")
        
    else:
        print(f"Processing failed: {results.get('message', 'Unknown error')}")
        

if __name__ == "__main__":

    main()
