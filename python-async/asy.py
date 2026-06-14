import time
import asyncio

import gc

async def fetch_data(print_output = False):
    if print_output:
        print("Starting the task....")
    await asyncio.sleep(3)
    if print_output:
        print("Completing the task....")
    return 10

async def main():
    
    # fetch_data is a function that mocks fetching data, takes 3 seconds ASYNC
    # Key here is it is 3 seconds ASYNC. Not a regular sleep
    # If coded correctly, this can allow something else to run while these 3 seconds pass
    
    # An async function's type is no different from a regular python function. Nothing special
    # print(type(fetch_data))
    
    # Returns a coroutine object, something special here. __call__ method overridden from a regular function???
    # print(type(fetch_data()))
    
    # Actually sleeps for 3 seconds, just like a regular time.sleep. Nothing too special here either
    # Await means, don't go ahead with executing anything else, until this one is done
    # await fetch_data()

    # Here is where special behaviour begins
    # result = asyncio.create_task(fetch_data(True))
    # print("Hi, this is executing something else. Starting message is present and the completion message should follow")
    # await result
    
    # # Same example as above, but we don't await result
    # result = asyncio.create_task(fetch_data(True))
    # # This print statement below runs before the print statement in the fetch_data function
    # print("Hi, this is executing something else. Starting message is BELOW and the completion message also BELOW")
    # # Notice how the print message in the above line appears before the print statement of fetch_data
    # # That's because control isn't handed over to the event loop, until the current functions execution is completed
    # # Or if there is an await, which is enqueued after the task creation
    # await result

    # # Getting the event loop to trigger before going onward to main
    # result = asyncio.create_task(fetch_data(True))
    # await asyncio.sleep(0)
    # # The above await forces trigger of the event loop
    # print("Hi, this is executing something else. Starting message is now ABOVE and the completion message BELOW")
    # await result

    
    # # To prove the event queue is queued in the order of FCFS
    # async def printer():
    #     await asyncio.sleep(0)
    #     print("Printer is second after task starting")
    # result = asyncio.create_task(fetch_data(True))
    # await printer()
    # # The above await forces trigger of the event loop
    # print("Hi, this is executing something else. Starting message is now ABOVE and the completion message BELOW")
    # await result

    # # Proving the queue with more than two functions
    # async def printer(number):
    #     await asyncio.sleep(0)
    #     print("Function call number", number)
    # result = asyncio.create_task(fetch_data(True))
    # var1 = asyncio.create_task(printer(1))
    # var2 = asyncio.create_task(printer(2))
    # var3 = asyncio.create_task(printer(3))
    # await result

    # result2 = await fetch_data()
    # result = asyncio.create_task(fetch_data())
    # print(result, result2)

    # This is a fire and forget. Task is created, queued on the event loop
    # Nothing happens as the task object is printed without even a warning
    # result = asyncio.create_task(fetch_data())
    # print(result)

    # result = asyncio.create_task(fetch_data())
    # print(await result)
    
    # # This takes 4 seconds because await blocks the event loop
    # result2 = await fetch_data()
    # result = asyncio.create_task(fetch_data())
    # print(await result, result2)
    
    # # This takes 2 seconds because the await comes after the task creation
    # result = asyncio.create_task(fetch_data())
    # result2 = await fetch_data()
    # print(await result, result2)

    # Task isn't completed as program is done and there's no await
    # Used for fire and forget like logs
    # asyncio.create_task(fetch_data(True))
    # This isn't an example of garbage collection this is just fire and forget

    # # Garbage collection
    # asyncio.create_task(fetch_data(True))
    # await asyncio.sleep(5)
    # # The fetch_data task created above is now garbage collected, the second print statement is run
    # # This is because the second sleep is awaited, so the fetch_data function is able to complete

    # asyncio.create_task(fetch_data(True))
    # await asyncio.sleep(5)
    # gc.collect()
    # # 1. fetch_data queued. Ready Queue = [fetch_data], Timer Queue = []
    # # 2. main execution continues.
    # # 3. main hits 'await sleep(5)', yields control. Ready Queue = [fetch_data], Timer Queue = [main (5s)]
    # # 4. Event Loop takes over, runs fetch_data from Ready Queue. Ready Queue = []
    # # 5. fetch_data runs, hits 'await sleep(3)', yields control. Ready Queue = [], Timer Queue = [fetch_data (3s), main (5s)]
    # # 6. Event Loop waits. At t=3.0s, fetch_data timer fires. Ready Queue = [fetch_data], Timer Queue = [main (5s)]
    # # 7. Event Loop runs fetch_data to completion. Ready Queue = [], Timer Queue = [main (5s)]
    # # 8. Event Loop waits. At t=5.0s, main timer fires. Ready Queue = [main], Timer Queue = []
    # # 9. main resumes, runs gc.collect(). fetch_data task has already finished and is not GC'd mid-flight.

    asyncio.create_task(fetch_data(True))
    await asyncio.sleep(2)
    gc.collect()
    # Here GC Collects the first task, and the completion print statement isn't done




if __name__ == "__main__":
    
    start_time = time.perf_counter()
    asyncio.run(main())
    end_time = time.perf_counter()

    execution_time = end_time - start_time
    print(f"Function took {execution_time:.6f} seconds to execute.")
