#!/usr/bin/env bash
# Dựng SocialNetwork (27 dịch vụ) của AIOpsLab trên lab1 và chạy tải nền, giống lần đánh giá RCA.
# Dùng:  bash dung-socialnetwork.sh        dựng
#        bash dung-socialnetwork.sh go     gỡ hết sau buổi demo
set -euo pipefail
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/lab1.yaml}"
cd "$(dirname "$0")"
NS=test-social-network
APPS=8038be6b4989c647126f27715acc591c47133c2d   # aiopslab-applications mà AIOpsLab 576c3f0 ghim
CHART=socialNetwork/helm-chart/socialnetwork

if [ "${1:-}" = go ]; then
  kubectl delete job demo-load -n default --ignore-not-found
  kubectl delete configmap wrk2-payload-script -n default --ignore-not-found
  helm uninstall social-network -n $NS || true
  kubectl delete ns $NS --ignore-not-found --wait=false
  exit 0
fi

# 1. Lấy chart, khóa TLS và script tải của SocialNetwork đúng bản AIOpsLab dùng
if [ ! -d socialNetwork ]; then
  curl -sL "https://codeload.github.com/xlab-uiuc/aiopslab-applications/tar.gz/$APPS" |
    tar xz --strip-components=1 "aiopslab-applications-$APPS/socialNetwork"
fi

# 2. Namespace cho phép Chaos Mesh tiêm lỗi, secret TLS cho MongoDB
kubectl create ns $NS --dry-run=client -o yaml | kubectl apply -f -
kubectl annotate ns $NS chaos-mesh.org/inject=enabled --overwrite
kubectl create secret generic mongodb-tls -n $NS --from-file=tls.pem=$CHART/tls.pem \
  --from-file=ca.crt=$CHART/ca.crt --dry-run=client -o yaml | kubectl apply -f -

# 3. Cài chart; init container clone DeathStarBench nông cho nhanh (socialnetwork-lab1.yaml)
helm upgrade --install social-network $CHART -n $NS -f ../socialnetwork-lab1.yaml
kubectl wait --for=condition=Available deploy --all -n $NS --timeout=900s

# 4. Tải nền: wrk2 gửi compose-post 10 yêu cầu/giây trong 2 giờ
kubectl create configmap wrk2-payload-script -n default \
  --from-file=socialNetwork/wrk2/scripts/social-network/compose-post.lua --dry-run=client -o yaml | kubectl apply -f -
kubectl delete job demo-load -n default --ignore-not-found
kubectl apply -n default -f - <<'EOF'
apiVersion: batch/v1
kind: Job
metadata: {name: demo-load}
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: wrk2
        image: deathstarbench/wrk2-client:latest
        args: [wrk, -D, exp, -t, "2", -c, "2", -d, "7200s", -L, -s, /scripts/compose-post.lua,
               "http://nginx-thrift.test-social-network.svc:8080", -R, "10", --latency]
        volumeMounts: [{name: s, mountPath: /scripts/compose-post.lua, subPath: compose-post.lua}]
      volumes: [{name: s, configMap: {name: wrk2-payload-script}}]
EOF

kubectl get deploy -n $NS
echo "Xong. Để tải chạy ít nhất 30 phút rồi mới tiêm lỗi: bash tiem-loi.sh"
