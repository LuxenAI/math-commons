"""Compare two fixed inputs with Segno's native segment interface."""

from native_tuned_prior import check


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(['native-middle/L-26','native-fast/L-9'])
