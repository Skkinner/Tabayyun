const DATE = /(\d{4}-\d{2}-\d{2})/;

export function LtrRuns({ text }: { text: string }) {
  const parts = text.split(DATE);
  return (
    <>
      {parts.map((part, index) =>
        index % 2 === 1 ? (
          <bdi key={index} dir="ltr">
            {part}
          </bdi>
        ) : (
          part
        ),
      )}
    </>
  );
}
