def aggregate(lines: list[str]) -> dict[str, int]:
    result = {"INFO": 0, "WARNING": 0, "ERROR": 0}
    for line in lines:
        for level in result:
            if level in line:
                result[level] += 1
                break
    return result
