import os
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.features import rasterize

def download_tif(config, band_name: str, logger, bbox: list, url: str) -> str:
        """
        Download and crop a Landsat band to San Francisco area.

        Args:
            url: URL to the band GeoTIFF
            band_name: Name of the band (red, green, blue)
            logger: Logger for logging messages
            bbox: Bounding box for cropping [minx, miny, maxx, maxy]

        Returns:
            Path to cropped band file
        """
        logger.info(f"Processing {band_name} band")

        output_path = os.path.join(config.get("TemporaryDir"), f"{band_name}_band.tif")
        
        # Read the band data and crop to San Francisco
        with rasterio.open(url) as src:
            # Convert bbox to source CRS
            left, bottom, right, top = rasterio.warp.transform_bounds(
                config.get("CRS"), src.crs, *bbox
            )

            # Create window for cropping
            window = rasterio.windows.from_bounds(
                left, bottom, right, top, src.transform
            )

            # Read data within window
            data = src.read(1, window=window)
            transform = src.window_transform(window)

            # Write cropped data
            with rasterio.open(
                output_path, 'w',
                driver='GTiff',
                height=data.shape[0],
                width=data.shape[1],
                count=1,
                dtype=data.dtype,
                crs=src.crs,
                transform=transform
            ) as dst:
                dst.write(data, 1)

        return output_path