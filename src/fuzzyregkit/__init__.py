"""fuzzyregkit - a unified toolkit for fuzzy regression.

Every model is tied to a published article or package (see :mod:`fuzzyregkit.references`).
"""
from . import distances, references
from .distances import (bertoluzza_sq, coppi_sq, coverage, diamond_sq, evaluate, fuzzy_r2, mae, mean_width,
                        overlap, rmse, support_l2_sq)
from .models import *  # noqa: F401,F403
from .numbers import FuzzyArray
from .registry import REGISTRY, list_methods, make, references_of
from .utils import bootstrap_bands, compare_models, make_fuzzy_data

__version__ = "1.0.0"
