# Board corner failures

The before images show the square outlines the detector found when it could not estimate the corners. The after images show the retained lines in red and the estimated corners in yellow.

## Image 9503

The perspective estimate from one small square distorted the rest of the grid enough to fail the checkerboard check. We added a retry that starts with a simpler affine fit, then estimates perspective once several squares agree. The largest corner error after the fix was 5.1 pixels.

[Before](9503-before.jpg) · [After](9503-after.png)

## Image 6151

Small breaks in the edge map left too few complete square outlines to fit a grid. We added a retry that closes small gaps in the outlines with a 3×3 filter. The detector still uses the original Hough segments to refine the corners. The largest corner error after the fix was 2.6 pixels.

[Before](6151-before.jpg) · [After](6151-after.png)
