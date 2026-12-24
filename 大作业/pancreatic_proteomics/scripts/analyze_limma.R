args <- commandArgs(trailingOnly=TRUE)
project <- if(length(args)) args[[1]] else 'pancreatic_proteomics'
.libPaths(c(normalizePath(file.path(project,'r_library')), .libPaths()))
suppressPackageStartupMessages(library(limma))
out <- file.path(project, 'results')
d <- as.matrix(read.csv(file.path(out,'paired_differences.csv'), row.names=1, check.names=FALSE))
storage.mode(d) <- 'double'
patients <- read.csv(file.path(out,'paired_patient_manifest.csv'), row.names=1, check.names=FALSE)

fit_comparison <- function(x, coverage, name) {
  minimum <- ceiling(ncol(x)*coverage)
  keep <- rowSums(!is.na(x)) >= minimum & apply(x,1,var,na.rm=TRUE)>0
  x <- x[keep,,drop=FALSE]
  design <- matrix(1,ncol(x),1,dimnames=list(colnames(x),'Tumor_minus_adjacent'))
  fit <- eBayes(lmFit(x,design), robust=TRUE, trend=FALSE)
  tab <- topTable(fit, coef=1, number=Inf, sort.by='none', adjust.method='BH', confint=TRUE)
  tab$gene <- rownames(tab)
  tab$complete_pairs <- rowSums(!is.na(x))
  tab$fraction_pairs_tumor_higher <- rowSums(x>0,na.rm=TRUE)/tab$complete_pairs
  tab$median_pair_log2FC <- apply(x,1,median,na.rm=TRUE)
  tab$ordinary_t_pvalue <- apply(x,1,function(v) t.test(v,mu=0)$p.value)
  tab$ordinary_t_BH <- p.adjust(tab$ordinary_t_pvalue,method='BH')
  stopifnot(max(abs(tab$logFC-rowMeans(x,na.rm=TRUE)))<1e-10)
  tab$up_candidate <- tab$adj.P.Val<.05 & tab$logFC>=1
  tab$down_candidate <- tab$adj.P.Val<.05 & tab$logFC<=-1
  write.csv(tab,file.path(out,paste0(name,'.csv')),row.names=FALSE,na='')
  cat(name, 'pairs=',ncol(x),'minimum=',minimum,'tested=',nrow(tab),
      'up=',sum(tab$up_candidate),'down=',sum(tab$down_candidate),'\n')
  invisible(tab)
}
main <- fit_comparison(d,.7,'limma_primary')
strict <- fit_comparison(d,.8,'limma_coverage80')
high <- rownames(patients)[patients$high_cellularity == 'True']
if(length(high)>=10) fit_comparison(d[,high,drop=FALSE],.7,'limma_high_cellularity')
sink(file.path(out,'R_sessionInfo.txt'))
print(sessionInfo())
cat('\nAnalysis: limma intercept on paired differences; robust=TRUE, trend=FALSE.\n')
cat('All reported BH values are adjusted separately within the respective tested protein set.\n')
sink()
