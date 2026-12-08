"""Simple Criminisi-style exemplar-based inpainting using cv2.matchTemplate."""
import cv2
import numpy as np


def inpaint(img, fill, source_ok, half=4, wx=250, wy=50, max_iter=20000):
    """Fill the pixels where `fill` is true with patches copied from elsewhere.

    Parameters
    ----------
    img : np.ndarray
        BGR uint8 image, modified in place.
    fill : np.ndarray
        Boolean mask of pixels to fill.
    source_ok : np.ndarray
        Boolean mask of pixels that may be used as source.
    half : int
        Half patch size.
    wx, wy : int
        Half width and half height of the search window around the target.

    Returns
    -------
    np.ndarray
        The image.
    """
    H, W = fill.shape
    P = 2 * half + 1
    fill = fill.copy()
    ys, xs = np.nonzero(fill)
    if len(ys) == 0:
        return img
    # Region of interest for priority computation
    pad = half + 3
    ry0, ry1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H)
    rx0, rx1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, W)
    conf = (~fill).astype(np.float32)
    kern = np.ones((3, 3), np.uint8)
    # Valid source patch centres: whole patch known and allowed
    good = ((~fill) & source_ok).astype(np.uint8)
    valid_c = cv2.erode(good, np.ones((P, P), np.uint8), borderType=cv2.BORDER_CONSTANT,
                        borderValue=0).astype(bool)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for _ in range(max_iter):
        f = fill[ry0:ry1, rx0:rx1]
        if not f.any():
            break
        fu = f.astype(np.uint8)
        known = 1 - fu
        front = f & cv2.dilate(known, kern).astype(bool)
        # confidence term
        c = cv2.boxFilter(conf[ry0:ry1, rx0:rx1], -1, (P, P), normalize=True,
                          borderType=cv2.BORDER_REPLICATE)
        # data term: masked gradient vs. front normal
        g = gray[ry0:ry1, rx0:rx1]
        gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
        kv = cv2.erode(known, kern, borderType=cv2.BORDER_REPLICATE).astype(np.float32)
        wsum = cv2.boxFilter(kv, -1, (P, P), normalize=False) + 1e-6
        gx = cv2.boxFilter(gx * kv, -1, (P, P), normalize=False) / wsum
        gy = cv2.boxFilter(gy * kv, -1, (P, P), normalize=False) / wsum
        fm = cv2.GaussianBlur(fu.astype(np.float32), (5, 5), 0)
        nx = cv2.Sobel(fm, cv2.CV_32F, 1, 0, ksize=3)
        ny = cv2.Sobel(fm, cv2.CV_32F, 0, 1, ksize=3)
        nn = np.sqrt(nx ** 2 + ny ** 2) + 1e-6
        d = np.abs(-gy * nx / nn + gx * ny / nn) / 255.0
        pri = np.where(front, c * (d + 0.05), -1)
        py, px = np.unravel_index(np.argmax(pri), pri.shape)
        py += ry0
        px += rx0
        # target patch (clip to image)
        ty0, ty1 = max(py - half, 0), min(py + half + 1, H)
        tx0, tx1 = max(px - half, 0), min(px + half + 1, W)
        tmpl = img[ty0:ty1, tx0:tx1].astype(np.float32)
        tmask = (~fill[ty0:ty1, tx0:tx1]).astype(np.float32)
        th, tw = tmpl.shape[:2]
        # search window (top-left corners of candidate patches)
        sy0, sy1 = max(ty0 - wy, 0), min(ty1 + wy, H)
        sx0, sx1 = max(tx0 - wx, 0), min(tx1 + wx, W)
        region = img[sy0:sy1, sx0:sx1].astype(np.float32)
        if tmask.sum() == 0:
            res = np.zeros((sy1 - sy0 - th + 1, sx1 - sx0 - tw + 1), np.float32)
        else:
            m3 = np.repeat(tmask[:, :, None], 3, axis=2)
            res = cv2.matchTemplate(region, tmpl, cv2.TM_SQDIFF, mask=m3)
        # candidate validity: centre of candidate patch must be a valid centre
        oy, ox = py - ty0, px - tx0
        vc = valid_c[sy0 + oy: sy0 + oy + res.shape[0], sx0 + ox: sx0 + ox + res.shape[1]]
        res = np.where(vc, res, np.inf)
        if not np.isfinite(res).any():
            # widen: fall back to OpenCV inpaint for this patch
            m = fill[ty0:ty1, tx0:tx1].astype(np.uint8) * 255
            sub = img[max(ty0 - 10, 0):ty1 + 10, max(tx0 - 10, 0):tx1 + 10]
            mm = np.zeros(sub.shape[:2], np.uint8)
            mm[ty0 - max(ty0 - 10, 0): ty0 - max(ty0 - 10, 0) + th,
               tx0 - max(tx0 - 10, 0): tx0 - max(tx0 - 10, 0) + tw] = m
            sub[:] = cv2.inpaint(sub, mm, 3, cv2.INPAINT_TELEA)
        else:
            by, bx = np.unravel_index(np.argmin(res), res.shape)
            src = img[sy0 + by: sy0 + by + th, sx0 + bx: sx0 + bx + tw]
            m = fill[ty0:ty1, tx0:tx1]
            img[ty0:ty1, tx0:tx1][m] = src[m]
            gray[ty0:ty1, tx0:tx1] = cv2.cvtColor(img[ty0:ty1, tx0:tx1],
                                                  cv2.COLOR_BGR2GRAY).astype(np.float32)
        cpatch = conf[ty0:ty1, tx0:tx1]
        newc = c[py - ry0, px - rx0]
        m = fill[ty0:ty1, tx0:tx1]
        cpatch[m] = newc
        fill[ty0:ty1, tx0:tx1] = False
    return img
