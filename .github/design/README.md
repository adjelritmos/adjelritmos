# Design do perfil

Todos os componentes visuais do README (hero, cartões, stack, percurso…) são SVG gerados por `build.py`, com versões clara e escura.

```bash
python3 .github/design/build.py   # regenera .github/assets/ui/
```

- Dados (projetos, percurso, stack): no topo de `build.py`
- Screenshots dos projetos: `screens/*.jpg`
- Ícones: Lucide (ISC) em `icons.json`; logótipos de tecnologias: skillicons.dev em `skill/`
- O painel de atividade e a snake são gerados pela Action `.github/workflows/profile.yml` no ramo `output`.
