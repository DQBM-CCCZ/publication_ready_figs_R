# Run from the extracted workshop root. No exports or changes to the participant's files.
library(ggplot2)
library(patchwork)
source('assets/toolkit/publication.R')
course <- readRDS('assets/data/data.rds')
d <- course$diff
samples <- course$anno
stopifnot(identical(names(course$counts)[-1], samples$Sample_ID))
samples$value <- as.numeric(course$counts[1, -1])
short <- subset(samples, time == '3 hour')
paired <- ggplot(d, aes(sucrose_3h_lfc, sucrose_24h_lfc)) +
  labs(x = '3 h log2 fold change', y = '24 h log2 fold change')
counts <- paired + geom_count() + scale_size_area(name = 'Genes', max_size = 6)
comparison <- counts + geom_abline(slope = 1, intercept = 0, linetype = 2) +
  coord_equal() + theme_publication(13)
distribution <- ggplot(d, aes(sucrose_24h_lfc)) +
  geom_histogram(binwidth = 0.2, center = 0, fill = 'grey35', colour = 'white') +
  labs(x = '24 h log2 fold change', y = 'Genes') + theme_publication(13)
by_group <- ggplot(samples, aes(time, value, colour = compound, shape = compound)) +
  geom_point(size = 4, position = position_dodge(width = 0.45)) +
  labs(x = NULL, y = paste(course$counts$Gene_ID[1], 'expression')) +
  theme_publication(13) + theme(legend.position = 'bottom')
profiles <- rbind(data.frame(time = '3 h', lfc = d$sucrose_3h_lfc, p = d$sucrose_3h_pval),
                  data.frame(time = '24 h', lfc = d$sucrose_24h_lfc, p = d$sucrose_24h_pval))
profiles$time <- factor(profiles$time, levels = c('3 h', '24 h'))
volcano <- ggplot(profiles, aes(lfc, -log10(p))) + geom_count(show.legend = FALSE) +
  labs(x = 'log2 fold change', y = '-log10 reported p') + theme_publication(13)
