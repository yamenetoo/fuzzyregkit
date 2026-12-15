"""Generate the TikZ flowcharts (docs/tikz/*.tex) and compile them to SVG and PNG.

Usage: python tools/make_figures.py      (needs pdflatex and pdftocairo)
"""
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIKZ, FIG = ROOT / "docs" / "tikz", ROOT / "docs" / "figures"
TIKZ.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

HDR = r"""\documentclass[tikz,border=6pt]{standalone}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric,arrows.meta,positioning,fit,calc}
\tikzset{box/.style={draw=#1!70!black,fill=#1!12,rounded corners=3pt,thick,align=center,minimum height=9mm,inner sep=5pt,font=\small},
 dec/.style={draw=orange!70!black,fill=orange!15,diamond,aspect=2.6,thick,align=center,inner sep=1pt,font=\footnotesize},
 arr/.style={-{Latex[length=2.6mm]},thick,draw=black!70}}
\begin{document}
"""
END = "\n\\end{document}\n"

FIGS = {}

FIGS["architecture"] = r"""
\begin{tikzpicture}[node distance=7mm and 9mm]
\node[box=blue,minimum width=40mm](num){\textbf{FuzzyArray}\\alpha-cuts ($n\times K$)\\triangular, trapezoidal,\\Gaussian, LR, interval, crisp};
\node[box=blue,right=of num,minimum width=34mm](clr){\textbf{CLR encoding}\\centre $m$, left $l$,\\right $r$ spreads};
\node[box=green,right=of clr,minimum width=44mm](base){\textbf{FuzzyRegressor}\\fit / predict / score / clone\\\texttt{reference} keys};
\node[box=green,below=12mm of base,minimum width=44mm](cw){\textbf{ComponentwiseRegressor}\\one crisp learner per $m,l,r$};
\node[box=green,right=of cw,minimum width=40mm](sp){\textbf{Special families}\\Tanaka LP, GLM, Beta,\\Panel, Time series};
\node[box=orange,below=12mm of clr,minimum width=34mm](dist){\textbf{distances}\\Diamond, Coppi,\\Bertoluzza, support-L2};
\node[box=orange,left=of dist,minimum width=40mm](met){\textbf{metrics}\\RMSE, MAE, fuzzy $R^2$,\\coverage, overlap};
\node[box=violet,below=12mm of cw,minimum width=44mm](reg){\textbf{registry}\\make(), list\_methods()};
\node[box=violet,left=of reg,minimum width=34mm](ref){\textbf{references}\\cite(), bibtex(),\\status};
\node[box=violet,left=of ref,minimum width=40mm](cmp){\textbf{utils}\\compare\_models,\\bootstrap\_bands,\\make\_fuzzy\_data};
\draw[arr](num)--(clr);\draw[arr](clr)--(base);\draw[arr](base)--(cw);
\draw[arr](base.south east)--(sp.north west);
\draw[arr](clr)--(dist);\draw[arr](dist)--(met);\draw[arr](cw)--(reg);\draw[arr](reg)--(ref);\draw[arr](ref)--(cmp);
\draw[arr,dashed](met.south)--(cmp.north);
\end{tikzpicture}"""

FIGS["pipeline"] = r"""
\begin{tikzpicture}[node distance=6mm]
\node[box=blue](a){Input: $X$ crisp or fuzzy,\\ $Y$ fuzzy (\texttt{FuzzyArray})};
\node[box=blue,right=of a](b){\texttt{design\_matrix}\\fuzzy $X\to(m,l,r)$ columns};
\node[box=blue,right=of b](c){\texttt{y.clr()}\\targets $m,\;l,\;r$};
\node[box=green,below=9mm of c](d){spread transform\\identity / log};
\node[box=green,left=of d](e){three crisp fits\\(published estimator)};
\node[box=green,left=of e](f){\texttt{predict}: $\hat m,\hat l,\hat r$};
\node[box=green,below=9mm of f](g){clip spreads\\$\ge$ \texttt{min\_spread}};
\node[box=blue,right=of g](h){\texttt{FuzzyArray.from\_clr}\\fuzzy prediction};
\node[box=orange,right=of h](i){\texttt{evaluate}: RMSE, $R^2$,\\coverage, overlap};
\draw[arr](a)--(b);\draw[arr](b)--(c);\draw[arr](c)--(d);\draw[arr](d)--(e);\draw[arr](e)--(f);\draw[arr](f)--(g);\draw[arr](g)--(h);\draw[arr](h)--(i);
\end{tikzpicture}"""

FIGS["selection"] = r"""
\begin{tikzpicture}[node distance=8mm and 4mm]
\node[box=blue](s){Your data};
\node[dec,below=7mm of s](d1){Response type?};
\draw[arr](s)--(d1);
\node[box=green,below left=14mm and 28mm of d1](ts){Fuzzy time series:\\\texttt{TimeSeriesFuzzy}};
\node[box=green,below=14mm of d1](u){Values in (0,1): \texttt{BetaFuzzy},\\\texttt{LogisticFuzzy}; counts: \texttt{GLMFuzzy}};
\node[dec,below right=12mm and 28mm of d1](d2){Real-valued\\goal?};
\draw[arr](d1)--node[above,sloped,font=\footnotesize]{time order}(ts);
\draw[arr](d1)--node[right,font=\footnotesize]{bounded / count}(u);
\draw[arr](d1)--node[above,sloped,font=\footnotesize]{real}(d2);
\node[box=green,below=22mm of d2](l2){High-dimensional:\\\texttt{LassoFuzzy}, \texttt{RidgeFuzzy},\\\texttt{PCRFuzzy}, \texttt{PLSFuzzy}};
\node[box=green,left=6mm of l2](l1){Linear, interpretable:\\\texttt{DiamondLS}, \texttt{TanakaLP},\\\texttt{PanelFuzzy}};
\node[box=green,right=6mm of l2](l3){Outliers / errors in $X$:\\\texttt{RobustMFuzzy}, \texttt{LMSFuzzy},\\\texttt{TheilSenFuzzy}, \texttt{TLSFuzzy}};
\node[box=green,below=10mm of l2](l4){Nonlinear: \texttt{SplineFuzzy}, \texttt{AdditiveFuzzy}, \texttt{LocalFuzzy},\\\texttt{GBMFuzzy}, \texttt{GPFuzzy}, \texttt{SVRFuzzy}, \texttt{TSKFuzzy}, \texttt{NeuralFuzzy}};
\draw[arr](d2)--(l1);\draw[arr](d2)--(l2);\draw[arr](d2)--(l3);
\draw[arr](l2)--(l4);
\end{tikzpicture}"""

FIGS["datatypes"] = r"""
\begin{tikzpicture}[node distance=6mm]
\node[box=blue,minimum width=36mm](x1){$X$ crisp\\($n\times p$ array)};
\node[box=blue,below=14mm of x1,minimum width=36mm](x2){$X$ fuzzy\\(FuzzyArray / list)};
\node[box=orange,right=30mm of x1,minimum width=30mm](y1){$Y$ fuzzy};
\node[box=orange,right=30mm of x2,minimum width=30mm](y2){$Y$ crisp};
\draw[arr](x1)--node[above,font=\footnotesize]{\texttt{crisp\_fuzzy}}(y1);
\draw[arr](x2)--node[below,font=\footnotesize]{\texttt{fuzzy\_crisp}}(y2);
\draw[arr](x2)--node[pos=.3,above,sloped,font=\footnotesize]{\texttt{fuzzy\_fuzzy}}(y1);
\end{tikzpicture}"""

FIGS["alphacuts"] = r"""
\begin{tikzpicture}[x=9mm,y=22mm]
\draw[-Latex](-0.3,0)--(8.6,0);\draw[-Latex](0,-0.05)--(0,1.25)node[left]{$\alpha$};
\fill[blue!12](1.2,0)--(3.6,1)--(7.4,0)--cycle;\draw[thick,blue!70!black](1.2,0)--(3.6,1)--(7.4,0);
\draw[dashed](0,1)--(3.6,1);\node at(-.3,1){1};
\foreach \a in {0.3,0.6}{\draw[red!70!black,thick](1.2+2.4*\a,\a)--(7.4-3.8*\a,\a);}
\node[red!70!black,font=\footnotesize,anchor=west] at(7.2-3.8*0.3,0.3){alpha-cut $[\underline y_\alpha,\overline y_\alpha]$};
\draw[<->](1.2,-0.18)--node[below,font=\footnotesize]{$l$}(3.6,-0.18);\draw[<->](3.6,-0.18)--node[below,font=\footnotesize]{$r$}(7.4,-0.18);
\draw[dotted](3.6,0)--(3.6,1);\node[above,font=\footnotesize] at(3.6,1){centre $m$};
\end{tikzpicture}"""

if __name__ == "__main__":
    for name, body in FIGS.items():
        (TIKZ / f"{name}.tex").write_text(HDR + body + END)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"], cwd=TIKZ,
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["pdftocairo", "-svg", str(TIKZ / f"{name}.pdf"), str(FIG / f"{name}.svg")], check=True)
        subprocess.run(["pdftocairo", "-png", "-r", "130", "-singlefile", str(TIKZ / f"{name}.pdf"), str(FIG / name)], check=True)
        print("built", name)
