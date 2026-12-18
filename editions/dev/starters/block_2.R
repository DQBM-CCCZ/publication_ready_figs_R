# Block 2: Map treatment to boxplot fill
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
long <- reshape2::melt(as.matrix(counts))
long$compound <- data$anno$compound[as.integer(long$Var2)]
ggplot(long, aes(Var2, value)) + geom_boxplot()
# Continue here.
