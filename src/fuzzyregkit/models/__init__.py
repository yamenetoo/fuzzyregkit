from .base import ComponentwiseRegressor, FuzzyRegressor, design_matrix
from .componentwise import (AdditiveFuzzy, DiamondLS, GBMFuzzy, GPFuzzy, KernelFuzzy, KNNFuzzy, KrigingFuzzy,
                            LassoFuzzy, LMSFuzzy, LocalFuzzy, NeuralFuzzy, PCRFuzzy, PLSFuzzy, PolynomialFuzzy,
                            QuantileFuzzy, RidgeFuzzy, RobustMFuzzy, SplineFuzzy, SVRFuzzy, TheilSenFuzzy, TLSFuzzy,
                            TSKFuzzy, WLSFuzzy)
from .special import (BetaFuzzy, GLMFuzzy, LogisticFuzzy, NonlinearFuzzy, PanelFuzzy, TanakaLP, TimeSeriesFuzzy)
