#!/bin/bash
source ~/anaconda3/etc/profile.d/conda.sh
conda activate airflow

export AIRFLOW_HOME=~/airflow-medical
export AIRFLOW__CORE__LOAD_EXAMPLES=False

airflow scheduler
