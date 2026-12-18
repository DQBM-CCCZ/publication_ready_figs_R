# Block 7: Assemble a heatmap, volcano plot, boxplot and gene table
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
library(patchwork)
library(gt)
summary(data$diff)
# Continue here.
