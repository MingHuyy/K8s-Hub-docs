#!/usr/bin/env bash
# Tiêm một lỗi vào một dịch vụ của SocialNetwork, như các bài AIOpsLab.
# Dùng:  bash tiem-loi.sh [loại lỗi] [dịch vụ]     mặc định: pod-failure user-service
#        bash tiem-loi.sh xoa [dịch vụ]          gỡ lỗi, trả dịch vụ về 1 bản sao
# Loại lỗi (Chaos Mesh): pod-failure (100 s), pod-kill, container-kill (200 s)
#          (kubectl)     scale0: scale về 0 như bài scale_pod_zero, kịch bản đã đánh giá
set -euo pipefail
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/lab1.yaml}"
NS=test-social-network
LOI=${1:-pod-failure}
DV=${2:-user-service}

case $LOI in
  xoa)
    kubectl delete podchaos --all -n $NS
    kubectl scale deployment "$DV" --replicas=1 -n $NS
    exit 0 ;;
  scale0)
    kubectl scale deployment "$DV" --replicas=0 -n $NS ;;
  pod-failure|pod-kill|container-kill)
    LAU=100s; THEM=""
    if [ "$LOI" = container-kill ]; then LAU=200s; THEM="  containerNames: [$DV]"; fi
    kubectl delete podchaos "demo-$LOI-$DV" -n $NS --ignore-not-found
    kubectl apply -f - <<EOF
apiVersion: chaos-mesh.org/v1alpha1
kind: PodChaos
metadata: {name: demo-$LOI-$DV, namespace: $NS}
spec:
  action: $LOI
  mode: one
  duration: $LAU
  selector: {namespaces: [$NS], labelSelectors: {app: $DV}}
$THEM
EOF
    ;;
  *) echo "Không có loại lỗi '$LOI'. Xem đầu tệp."; exit 1 ;;
esac

echo "Đã tiêm $LOI vào $DV lúc $(date +%H:%M:%S)."
echo "Chờ khoảng 2 phút, rồi vào K8s-Hub > RCA > New diagnosis: namespace $NS, Last 30 minutes, bật AI report."
