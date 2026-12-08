{{- define "telemetry-stack.name" -}}
{{- printf "%s-%s" (.root.Release.Name | trunc 47 | trimSuffix "-") .component -}}
{{- end -}}

{{- define "telemetry-stack.selector" -}}
app.kubernetes.io/instance: {{ .root.Release.Name | quote }}
app.kubernetes.io/name: {{ .component | quote }}
{{- end -}}
