from query_metrics import generate_query_metrics_report
from plot_metrics import generate_plot_metrics_report
from system_metrics import generate_system_pdf_report
from process_metrics import generate_process_pdf_report
from process_exporter_metrics import generate_report_process

## Query Metrics
generate_query_metrics_report()

## Plot Metrics
generate_plot_metrics_report()

## System Metrics
generate_system_pdf_report()

## Process Metrics
generate_process_pdf_report()

## Process Exporter Metrics
generate_report_process()