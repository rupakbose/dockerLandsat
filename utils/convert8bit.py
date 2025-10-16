import numpy as np

def convert_to_8bit(rgb_array: np.ndarray) -> np.ndarray:
        """
        Normalize RGB array to 8-bit values with gamma correction.

        Args:
            rgb_array: 3D numpy array with RGB values

        Returns:
            8-bit RGB array
        """
        # Apply percentile stretching for better visualization
        rgb_corrected = np.zeros_like(rgb_array, dtype=np.uint8)

        for i in range(3):
            band = rgb_array[:, :, i]
            # Remove outliers using percentile clipping
            p2, p98 = np.percentile(band[band > 0], (2, 98))
            band_clipped = np.clip(band, p2, p98)
            # Scale to 0-255
            if p98 > p2:
                band_scaled = ((band_clipped - p2) / (p98 - p2) * 255).astype(np.uint8)
            else:
                band_scaled = np.zeros_like(band, dtype=np.uint8)
            rgb_corrected[:, :, i] = band_scaled

        # Gamma correction
        gamma = 0.8
        rgb_corrected = np.power(rgb_corrected / 255.0, gamma) * 255

        return rgb_corrected.astype(np.uint8)