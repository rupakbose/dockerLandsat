import os
import numpy as np
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt
# from shapely.geometry import box
import json

def create_map_overlay(tcc_georef_path: str, roads_gdf: gpd.GeoDataFrame, output_path: str, logger) -> str:
    """
    Create final map with road network overlay using
    transportation-engineering inspired symbology.
    """

    logger.info("Creating map with road overlay...")

    with rasterio.open(tcc_georef_path) as src:
        rgb_data = src.read()
        crs = src.crs
        bounds = src.bounds


    fig, ax = plt.subplots(figsize=(10, 10))
    rgb_display = np.transpose(rgb_data, (1, 2, 0))
    extent = [bounds.left, bounds.right, bounds.bottom, bounds.top]
    ax.imshow(rgb_display, extent=extent, aspect='auto')

    if roads_gdf.crs != crs:
        roads_gdf = roads_gdf.to_crs(crs)

    with open('roadstyle.json', 'r') as f:
        road_styles = json.load(f)


    
    legend_elements = plot_roads(ax, roads_gdf, road_styles)

    set_map_variables(ax, bounds, rgb_display, legend_elements)
    
    # Save map
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight", format="jpeg")
    plt.close()

    logger.info(f"Map with road overlay saved to {output_path}")
    return output_path



def plot_roads(ax, roads_gdf, road_styles):
    '''Plot road network with specified styles.'''

    legend_elements = []
    for road_type, style in road_styles.items():
        if road_type == "other":
            mask = ~roads_gdf["highway"].isin(road_styles.keys())
        else:
            mask = roads_gdf["highway"] == road_type

        if not mask.any():
            continue

        roads_gdf[mask].plot(
            ax=ax,
            color=style["color"],
            linewidth=style["lw"],
            linestyle=style["ls"],
            alpha=0.9,
            label=road_type
        )

        legend_elements.append(
            plt.Line2D([0], [0],
                    color=style["color"],
                    linewidth=style["lw"],
                    linestyle=style["ls"],
                    label=road_type)
        )

    return legend_elements


def set_map_variables(ax, bounds, rgb_display, legend_elements):
    ax.set_title("San Francisco Road Network",
                fontsize=14, fontweight="bold")
    ax.set_xlabel("Longitude", fontsize=12)
    ax.set_ylabel("Latitude", fontsize=12)

    # Legend (only road types present)
    ax.legend(handles=legend_elements, loc="upper right", fontsize=9, frameon=True)

    
    ax.set_xlim(bounds.left, bounds.right)
    ax.set_ylim(bounds.bottom, bounds.top)
    

    # Add north arrow (using annotation outside image area)
    ax.annotate(
        'N',
        xy=(0.97, 0.18), xycoords='axes fraction',
        xytext=(0.97, 0.10), textcoords='axes fraction',
        fontsize=18, ha='center', va='center',
        fontweight='bold', color='black',
        arrowprops=dict(arrowstyle='-|>', color='black', lw=2, mutation_scale=18),
        clip_on=False
    )
