import os
import logging
from typing import Dict, Any
import numpy as np
import rasterio
from PIL import Image
import geopandas as gpd
import osmnx as ox
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pystac_client import Client
from shapely.geometry import box, LineString
import planetary_computer as pc
import warnings
import yaml

from utils.search import search_first
from utils.save_tif import download_tif
from utils.convert8bit import convert_to_8bit
from utils.road_network import get_road_network
from utils.map_overlay import create_map_overlay

class LandsatProcessor:
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        self.config = config
        self.logger = logger
        y,x = config.get("center")
        
        w = config.get("Width")
        h = config.get("Height")
        self.bbox = [x - w/2, y - h/2, x + w/2, y + h/2]
        
        self.output_dir = config.get("OutputDir")
        self.temp_dir = config.get("TemporaryDir")
        self.ensure_directories()

    def ensure_directories(self):
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)

    def find_landsat_scene(self) -> Dict[str, Any]:
        """
        Find a recent Landsat-8 scene covering San Francisco using STAC API.

        Returns:
            Dict containing scene information and download URLs
        """

        self.logger.info("Searching for recent Landsat-8 scenes over San Francisco...")
        self.best_item = search_first(self.config)
        if not self.best_item:
            raise ValueError(f"No suitable Landsat-8 scenes found for bbox {self.bbox}")

        self.logger.info(f"Selected scene: {self.best_item.id}")
        self.logger.info(f"Date: {self.best_item.datetime}")
        self.logger.info(f"Cloud cover: {self.best_item.properties.get('eo:cloud_cover', 'N/A')}%")

        info = {}
        for band in self.config.get("Bands"):
            info[f"{band}_url"] = pc.sign(self.best_item.assets[band].href)

        return info
        
    
    def download_and_crop_band(self):
        self.logger.info("Downloading and cropping RGB bands...")
        path_dict = {}
        for band in self.config.get("Bands"):
            url = pc.sign(self.best_item.assets[band].href)
            path = download_tif(self.config, band, self.logger, self.bbox, url)
            path_dict[band] = path
        return path_dict


    def create_true_color_composite(self, red_path: str, green_path: str, blue_path: str) -> str:
        """
        Create a true-color image from RGB bands.

        Args:
            red_path: Path to red band file
            green_path: Path to green band file  
            blue_path: Path to blue band file

        Returns:
            Path to true-color image file
        """
        self.logger.info("Creating true-color image...")

        output_path = os.path.join(self.output_dir, "tci.jpg")

        # Read all bands
        with rasterio.open(red_path) as red_src:
            red_data = red_src.read(1)
            profile = red_src.profile
            
        with rasterio.open(green_path) as green_src:
            green_data = green_src.read(1)

        with rasterio.open(blue_path) as blue_src:
            blue_data = blue_src.read(1)

        rgb_stack = np.dstack((red_data, green_data, blue_data))

        # Convert to 8-bit and apply gamma correction and save
        rgb_normalized = convert_to_8bit(rgb_stack)
        image = Image.fromarray(rgb_normalized, 'RGB')
        image.save(output_path, 'JPEG', quality=100)

        # Also save georeferenced version for mapping
        georef_path = os.path.join(self.temp_dir, "tcc_georef.tif")
        profile.update({
            'count': 3,
            'dtype': 'uint8'
        })

        with rasterio.open(georef_path, 'w', **profile) as dst:
            dst.write(rgb_normalized.transpose(2, 0, 1))

        self.logger.info(f"True-color image saved to {output_path}")
        return output_path, georef_path
    

    def cleanup_temp_files(self) -> None:
        """Clean up temporary files."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            self.logger.info("Temporary files cleaned up")

    