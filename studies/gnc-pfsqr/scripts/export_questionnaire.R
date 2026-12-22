# Run locally after confirming from source documentation that row order
# is identical across the four items. Row numbers are not independently
# verified respondent identifiers. Never merge by row if alignment is unclear.
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 2 || args[1] != "--confirmed-alignment")
  stop("Usage: Rscript scripts/export_questionnaire.R --confirmed-alignment questionnaire.csv")
if (!requireNamespace("FuzzyStatTra", quietly=TRUE))
  stop("Install FuzzyStatTra from CRAN first")
e <- new.env()
items <- c("M1","M2","M3","S1")
for (name in items) data(list=name, package="FuzzyStatTra", envir=e)
v <- lapply(items, function(n) as.matrix(get(n,envir=e)))
stopifnot(all(vapply(v,nrow,integer(1))==69L),all(vapply(v,ncol,integer(1))==4L))
out <- data.frame(id=seq_len(69))
prefix <- c("y","x1","x2","x3")
for(i in seq_along(v)) {
  # Explicit documented endpoint order: inf0,inf1,sup1,sup0.
  required <- c("inf0","inf1","sup1","sup0")
  stopifnot(all(required %in% colnames(v[[i]])))
  z <- as.data.frame(v[[i]][,required,drop=FALSE])
  names(z) <- paste0(prefix[i],"_",letters[1:4])
  out <- cbind(out,z)
}
write.csv(out,args[2],row.names=FALSE)
