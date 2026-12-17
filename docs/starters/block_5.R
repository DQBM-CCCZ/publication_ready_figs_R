# Block 5: Create a reusable theme and export the plot at journal size
# Run from the course project root.
library(ggplot2)
data <- readRDS("assets/data/data.rds")
counts <- data$counts[, -1]
rownames(counts) <- data$counts$Gene_ID
p <- ggplot(data$diff, aes(sucrose_24h_lfc)) + geom_histogram(bins = 30)
print(p)
# Continue here.
