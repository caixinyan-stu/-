args <- commandArgs(trailingOnly = TRUE)
project <- if (length(args)) args[[1]] else "pancreatic_proteomics"
library_dir <- file.path(project, "r_library")
dir.create(library_dir, recursive = TRUE, showWarnings = FALSE)
.libPaths(c(normalizePath(library_dir), .libPaths()))
options(repos = c(BioC = "https://bioconductor.org/packages/3.20/bioc",
                  CRAN = "https://cloud.r-project.org"), timeout = 300)
for (package in c("limma", "statmod")) {
  if (!requireNamespace(package, quietly = TRUE)) {
    install.packages(package, lib = library_dir, type = "binary")
  }
  stopifnot(requireNamespace(package, quietly = TRUE))
  cat(package, as.character(packageVersion(package)), "\n")
}
