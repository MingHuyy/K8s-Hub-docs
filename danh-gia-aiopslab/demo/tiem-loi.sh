#!/usr/bin/env bash
# Tiêm lỗi của bài scale_pod_zero_social_net (kịch bản đã đánh giá): scale user-service về 0.
# Dùng:  bash tiem-loi.sh        tiêm lỗi
#        bash tiem-loi.sh xoa    trả user-service về 1 bản sao (khi chưa sửa bằng K8s-Hub)
set -euo pipefail
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/lab1.yaml}"
NS=test-social-network

if [ "${1:-}" = xoa ]; then
  kubectl scale deployment user-service --replicas=1 -n $NS
  exit 0
fi

kubectl scale deployment user-service --replicas=0 -n $NS
echo "Đã scale user-service về 0 lúc $(date +%H:%M:%S)."
echo "Chờ khoảng 2 phút, rồi vào K8s-Hub > RCA > New diagnosis: namespace $NS, Last 30 minutes, bật AI report."
