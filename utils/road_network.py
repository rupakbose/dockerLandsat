import geopandas as gpd
import osmnx as ox
from shapely.geometry import box


def get_road_network(logger, bbox) -> gpd.GeoDataFrame:
    """
    Download road network for San Francisco from OpenStreetMap.

    Returns:
        GeoDataFrame containing road network
    """
    logger.info("Downloading road network from OpenStreetMap...")

   
    selected_polygon = box(*bbox)

   
    G = ox.graph_from_polygon(
        selected_polygon,
        network_type='drive',
        simplify=False,
        retain_all=True
    )

    # Convert to GeoDataFrame
    edges_gdf = ox.graph_to_gdfs(G, nodes=False, edges=True)

    logger.info(f"Downloaded {len(edges_gdf)} road segments")
    return edges_gdf

    