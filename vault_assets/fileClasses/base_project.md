---
limit: 200
mapWithTag: false
fields:
  - name: type
    type: Select
    options:
      valuesList:
        "1": "project"
    id: bp01
  - name: subtype
    type: Select
    options:
      valuesList:
        "1": "coding"
        "2": "ai_exp"
        "3": "book"
        "4": "general_task"
    id: bp02
  - name: title
    type: Input
    id: bp03
  - name: category
    type: Select
    options:
      valuesList:
        "1": "work"
        "2": "personal"
    id: bp04
  - name: status
    type: Select
    options:
      valuesList:
        "1": "active"
        "2": "paused"
        "3": "done"
        "4": "archived"
    id: bp05
  - name: priority
    type: Select
    options:
      valuesList:
        "1": "high"
        "2": "medium"
        "3": "low"
    id: bp06
  - name: deadline
    type: Date
    id: bp07
  - name: color
    type: Input
    id: bp08
  - name: version_current
    type: Input
    id: bp09
  - name: version_prod
    type: Input
    id: bp10
  - name: prod_deployed
    type: Boolean
    id: bp11
  - name: local_paths
    type: Multi
    id: bp12
  - name: external_links
    type: Multi
    id: bp13
---
